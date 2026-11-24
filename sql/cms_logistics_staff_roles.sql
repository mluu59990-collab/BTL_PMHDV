-- Nạp script này trước các file stored procedure mới khi nâng cấp database cũ.
-- Các tài khoản vai trò cũ bị khóa và chuyển về SALE, quản lý xét cấp lại quyền sau.
USE cms_logistics;
DROP PROCEDURE IF EXISTS sp_cap_nhat_vai_tro;
DELIMITER $$
CREATE PROCEDURE sp_cap_nhat_vai_tro()
BEGIN
    IF EXISTS (
        SELECT 1 FROM information_schema.table_constraints
        WHERE constraint_schema=DATABASE() AND table_name='nguoi_dung'
          AND constraint_name='nguoi_dung_chk_1' AND constraint_type='CHECK'
    ) THEN
        ALTER TABLE nguoi_dung DROP CHECK nguoi_dung_chk_1;
    END IF;

    UPDATE ma_lam_moi r JOIN nguoi_dung u ON u.ma=r.ma_nguoi_dung
    SET r.ngay_thu_hoi=UTC_TIMESTAMP(6)
    WHERE u.vai_tro NOT IN ('ADMIN','MANAGER','SALE') AND r.ngay_thu_hoi IS NULL;
    UPDATE nguoi_dung SET vai_tro='SALE',trang_thai='LOCKED'
    WHERE vai_tro NOT IN ('ADMIN','MANAGER','SALE');
    ALTER TABLE nguoi_dung ADD CONSTRAINT nguoi_dung_chk_1
        CHECK (vai_tro IN ('ADMIN','MANAGER','SALE'));

    IF EXISTS (
        SELECT 1 FROM information_schema.columns
        WHERE table_schema=DATABASE() AND table_name='khach_hang'
          AND column_name='ma_nguoi_dung'
    ) THEN
        ALTER TABLE khach_hang DROP FOREIGN KEY khach_hang_ibfk_1;
        ALTER TABLE khach_hang DROP INDEX ma_nguoi_dung;
        ALTER TABLE khach_hang DROP COLUMN ma_nguoi_dung;
    END IF;
END$$
DELIMITER ;
CALL sp_cap_nhat_vai_tro();
DROP PROCEDURE sp_cap_nhat_vai_tro;
