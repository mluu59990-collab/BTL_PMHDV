-- Báo cáo chỉ đọc, dùng dữ liệu đơn vận chuyển, kiện và sổ thu/hoàn.
USE cms_logistics;
DELIMITER $$
DROP PROCEDURE IF EXISTS sp_report_orders$$
CREATE PROCEDURE sp_report_orders(IN p_actor BIGINT)
BEGIN
    IF NOT EXISTS(
        SELECT 1 FROM nguoi_dung WHERE ma=p_actor AND trang_thai='ACTIVE'
        AND vai_tro IN ('ADMIN','MANAGER')
    ) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='FORBIDDEN'; END IF;

    SELECT trang_thai AS status, COUNT(*) AS order_count
    FROM don_hang GROUP BY trang_thai;
END$$

DROP PROCEDURE IF EXISTS sp_report_warehouses$$
CREATE PROCEDURE sp_report_warehouses(IN p_actor BIGINT)
BEGIN
    IF NOT EXISTS(
        SELECT 1 FROM nguoi_dung WHERE ma=p_actor AND trang_thai='ACTIVE'
        AND vai_tro IN ('ADMIN','MANAGER')
    ) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='FORBIDDEN'; END IF;

    SELECT k.ma AS warehouse_id, k.ma_kho AS warehouse_code, k.ten AS name,
           k.dang_hoat_dong AS is_active, COUNT(h.ma) AS package_count,
           COALESCE(SUM(h.khoi_luong_kg), 0.000) AS weight_kg
    FROM kho_hang k
    LEFT JOIN kien_hang h ON h.ma_kho_hang=k.ma AND h.trang_thai='IN_WAREHOUSE'
    GROUP BY k.ma, k.ma_kho, k.ten, k.dang_hoat_dong
    ORDER BY k.ma;
END$$

DROP PROCEDURE IF EXISTS sp_report_payments$$
CREATE PROCEDURE sp_report_payments(IN p_actor BIGINT, IN p_start DATETIME(6), IN p_end DATETIME(6))
BEGIN
    IF NOT EXISTS(
        SELECT 1 FROM nguoi_dung WHERE ma=p_actor AND trang_thai='ACTIVE'
        AND vai_tro IN ('ADMIN','MANAGER')
    ) THEN SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='FORBIDDEN'; END IF;

    IF p_start IS NULL OR p_end IS NULL OR p_start >= p_end THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT='INVALID_PERIOD';
    END IF;

    SELECT COUNT(CASE WHEN loai_giao_dich='PAYMENT' THEN 1 END) AS payment_count,
           COUNT(CASE WHEN loai_giao_dich='REFUND' THEN 1 END) AS refund_count,
           COALESCE(SUM(CASE WHEN loai_giao_dich='PAYMENT' THEN so_tien END), 0.00) AS total_paid,
           COALESCE(SUM(CASE WHEN loai_giao_dich='REFUND' THEN so_tien END), 0.00) AS total_refunded,
           COALESCE(SUM(CASE WHEN loai_giao_dich='PAYMENT' THEN so_tien ELSE -so_tien END), 0.00) AS net_paid
    FROM thanh_toan WHERE ngay_tao >= p_start AND ngay_tao < p_end;
END$$
DELIMITER ;
