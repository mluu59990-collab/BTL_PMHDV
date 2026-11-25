-- Chạy trước cms_logistics_erp.sql nếu database có các bảng CMS tên tiếng Anh.
USE cms_logistics;

DROP PROCEDURE IF EXISTS sp_doi_ten_bang_cms;

DELIMITER $$
CREATE PROCEDURE sp_doi_ten_bang_cms()
BEGIN
  DECLARE conflicting_tables INT DEFAULT 0;
  DECLARE rename_pairs TEXT;

  SELECT
    COALESCE(SUM(new_table.table_name IS NOT NULL), 0),
    GROUP_CONCAT(
      CONCAT('`', legacy.table_name, '` TO `', name_map.new_name, '`')
      ORDER BY name_map.old_name SEPARATOR ', '
    )
  INTO conflicting_tables, rename_pairs
  FROM (
    SELECT 'cms_records' AS old_name, 'ho_so' AS new_name
    UNION ALL SELECT 'cms_record_events', 'lich_su_ho_so'
    UNION ALL SELECT 'cms_attachments', 'tep_dinh_kem'
    UNION ALL SELECT 'cms_document_sequences', 'bo_dem_chung_tu'
    UNION ALL SELECT 'cms_document_approvers', 'quyen_duyet_chung_tu'
  ) AS name_map
  JOIN information_schema.tables AS legacy
    ON legacy.table_schema = DATABASE() AND legacy.table_name = name_map.old_name
  LEFT JOIN information_schema.tables AS new_table
    ON new_table.table_schema = DATABASE() AND new_table.table_name = name_map.new_name;

  IF conflicting_tables > 0 THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Đã tồn tại cả tên bảng cũ và mới. Hãy đối chiếu dữ liệu trước khi đổi tên.';
  END IF;

  IF rename_pairs IS NOT NULL THEN
    SET @doi_ten_bang_cms = CONCAT('RENAME TABLE ', rename_pairs);
    PREPARE doi_ten_stmt FROM @doi_ten_bang_cms;
    EXECUTE doi_ten_stmt;
    DEALLOCATE PREPARE doi_ten_stmt;
  END IF;
END$$
DELIMITER ;

CALL sp_doi_ten_bang_cms();
DROP PROCEDURE sp_doi_ten_bang_cms;
