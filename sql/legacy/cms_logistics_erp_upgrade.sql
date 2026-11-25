-- Chạy sau cms_logistics_erp.sql nếu đã dùng các bảng CMS cũ.
-- Dừng Backend trước khi chuyển để các ID và liên kết được sao chép nhất quán.
USE cms_logistics;

DROP PROCEDURE IF EXISTS sp_upgrade_cms_records;

DELIMITER $$
CREATE PROCEDURE sp_upgrade_cms_records()
BEGIN
  DECLARE done BOOLEAN DEFAULT FALSE;
  DECLARE old_entity VARCHAR(40);
  DECLARE parent_kind VARCHAR(40);
  DECLARE entities CURSOR FOR
    SELECT entity, parent_entity
    FROM (
      SELECT 1 AS step, 'catalog' AS entity, NULL AS parent_entity
      UNION ALL SELECT 2, 'lcc_fees', NULL
      UNION ALL SELECT 3, 'brand_rights', NULL
      UNION ALL SELECT 4, 'products', NULL
      UNION ALL SELECT 5, 'purchase_orders', NULL
      UNION ALL SELECT 6, 'purchase_tracking', 'purchase_orders'
      UNION ALL SELECT 7, 'trade_partners', NULL
      UNION ALL SELECT 8, 'invoice_customers', NULL
      UNION ALL SELECT 9, 'contracts', 'invoice_customers'
      UNION ALL SELECT 10, 'customs_entries', NULL
      UNION ALL SELECT 11, 'invoices', 'contracts'
    ) AS ordered_entities
    ORDER BY step;
  DECLARE CONTINUE HANDLER FOR NOT FOUND SET done = TRUE;
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;

  START TRANSACTION;
  OPEN entities;
  copy_records: LOOP
    FETCH entities INTO old_entity, parent_kind;
    IF done THEN
      LEAVE copy_records;
    END IF;
    IF EXISTS (
      SELECT 1 FROM information_schema.tables
      WHERE table_schema = DATABASE() AND table_name = CONCAT('cms_', old_entity)
    ) THEN
      SET @copy_records_sql = CONCAT(
        'INSERT INTO ho_so(entity,id,code,status,customer_id,parent_entity,parent_id,',
        'actor_id,data,created_at,updated_at) SELECT ', QUOTE(old_entity),
        ', r.id,r.code,r.status,r.customer_id,IF(r.parent_id IS NULL,NULL,',
        COALESCE(QUOTE(parent_kind), 'NULL'),
        '),r.parent_id,r.actor_id,r.data,r.created_at,r.updated_at FROM cms_', old_entity,
        ' r LEFT JOIN ho_so n ON n.entity=', QUOTE(old_entity),
        ' AND n.id=r.id WHERE n.id IS NULL'
      );
      PREPARE copy_records_stmt FROM @copy_records_sql;
      EXECUTE copy_records_stmt;
      DEALLOCATE PREPARE copy_records_stmt;
    END IF;
  END LOOP;
  CLOSE entities;

  IF EXISTS (SELECT 1 FROM information_schema.tables
             WHERE table_schema = DATABASE() AND table_name = 'cms_purchase_shipping') THEN
    UPDATE ho_so r
    JOIN cms_purchase_shipping s ON s.purchase_id = r.id
    SET r.shipment_id = s.shipment_id
    WHERE r.entity = 'purchase_orders' AND r.shipment_id IS NULL;
  END IF;

  IF EXISTS (SELECT 1 FROM information_schema.tables
             WHERE table_schema = DATABASE() AND table_name = 'cms_official_invoice_numbers') THEN
    UPDATE ho_so r
    JOIN cms_official_invoice_numbers i ON i.invoice_id = r.id
    SET r.invoice_number = i.invoice_number
    WHERE r.entity = 'invoices' AND r.invoice_number IS NULL;
  END IF;
  COMMIT;
END$$
DELIMITER ;

CALL sp_upgrade_cms_records();
DROP PROCEDURE sp_upgrade_cms_records;
