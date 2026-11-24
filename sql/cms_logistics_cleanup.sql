-- Dùng cho database hiện có, sau khi nạp cms_logistics_procedures.sql phiên bản mới.
USE cms_logistics;

DROP PROCEDURE IF EXISTS sp_don_du_lieu_cu;

DELIMITER $$
CREATE PROCEDURE sp_don_du_lieu_cu()
BEGIN
  DECLARE done BOOLEAN DEFAULT FALSE;
  DECLARE record_type VARCHAR(40);
  DECLARE record_id BIGINT;
  DECLARE record_data JSON;
  DECLARE item_index INT;
  DECLARE item_count INT;
  DECLARE item_path VARCHAR(40);
  DECLARE records CURSOR FOR
    SELECT entity, id, data
    FROM ho_so
    WHERE (entity = 'purchase_orders' AND JSON_CONTAINS_PATH(
             data, 'one', '$.items[*].source_url'))
       OR (entity = 'customs_entries' AND JSON_CONTAINS_PATH(
             data, 'one', '$.items[*].image_url', '$.items[*].reference_unit_price_usd'));
  DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  START TRANSACTION;
  UPDATE ho_so SET data = JSON_REMOVE(data, '$.manufacturer', '$.invoice_name', '$.image_url')
  WHERE entity = 'products';
  UPDATE ho_so SET data = JSON_REMOVE(data, '$.misa_code', '$.wallet_balance')
  WHERE entity = 'invoice_customers';
  UPDATE ho_so SET data = JSON_REMOVE(
    data, '$.receiver_name', '$.receiver_phone', '$.receiver_address', '$.quote.check_reference')
  WHERE entity = 'purchase_orders';

  OPEN records;
  clean_items: LOOP
    FETCH records INTO record_type, record_id, record_data;
    IF done THEN
      LEAVE clean_items;
    END IF;
    SET item_index = 0;
    SET item_count = JSON_LENGTH(record_data, '$.items');
    WHILE item_index < item_count DO
      SET item_path = CONCAT('$.items[', item_index, ']');
      IF record_type = 'purchase_orders' THEN
        SET record_data = JSON_REMOVE(record_data, CONCAT(item_path, '.source_url'));
      ELSE
        SET record_data = JSON_REMOVE(
          record_data, CONCAT(item_path, '.image_url'), CONCAT(item_path, '.reference_unit_price_usd'));
      END IF;
      SET item_index = item_index + 1;
    END WHILE;
    UPDATE ho_so SET data = record_data WHERE entity = record_type AND id = record_id;
  END LOOP;
  CLOSE records;
  COMMIT;

  IF EXISTS (
    SELECT 1 FROM information_schema.columns
    WHERE table_schema = DATABASE()
      AND table_name = 'nguoi_dung' AND column_name = 'lan_dang_nhap_cuoi'
  ) THEN
    ALTER TABLE nguoi_dung DROP COLUMN lan_dang_nhap_cuoi;
  END IF;
END$$
DELIMITER ;

CALL sp_don_du_lieu_cu();
DROP PROCEDURE sp_don_du_lieu_cu;
