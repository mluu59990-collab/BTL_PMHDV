-- Các bảng bổ sung cho Sản phẩm, Đặt hàng và Chứng từ.
USE cms_logistics;

CREATE TABLE IF NOT EXISTS ho_so (
  entity VARCHAR(40) NOT NULL,
  id BIGINT NOT NULL AUTO_INCREMENT,
  code VARCHAR(140) NOT NULL,
  status VARCHAR(35) NOT NULL,
  customer_id BIGINT NULL,
  parent_entity VARCHAR(40) NULL,
  parent_id BIGINT NULL,
  actor_id BIGINT NOT NULL,
  data JSON NOT NULL,
  shipment_id BIGINT NULL,
  invoice_number VARCHAR(100) NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (entity, id),
  UNIQUE KEY uq_record_code (entity, code),
  UNIQUE KEY uq_purchase_shipment (shipment_id),
  UNIQUE KEY uq_invoice_number (invoice_number),
  KEY ix_id (id),
  KEY ix_customer (entity, customer_id, id),
  KEY ix_status (entity, status, id),
  KEY ix_parent (entity, parent_id, id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  FOREIGN KEY (parent_entity, parent_id) REFERENCES ho_so(entity, id),
  FOREIGN KEY (shipment_id) REFERENCES don_hang(ma),
  CHECK ((parent_entity IS NULL) = (parent_id IS NULL)),
  CHECK (parent_entity IS NULL OR
    (entity = 'purchase_tracking' AND parent_entity = 'purchase_orders') OR
    (entity = 'contracts' AND parent_entity = 'invoice_customers') OR
    (entity = 'invoices' AND parent_entity = 'contracts')),
  CHECK (shipment_id IS NULL OR entity = 'purchase_orders'),
  CHECK (invoice_number IS NULL OR entity = 'invoices')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS lich_su_ho_so (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  entity VARCHAR(40) NOT NULL,
  record_id BIGINT NOT NULL,
  actor_id BIGINT NOT NULL,
  action VARCHAR(50) NOT NULL,
  payload JSON NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_record (entity, record_id, id),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS bo_dem_chung_tu (
  series VARCHAR(30) NOT NULL PRIMARY KEY,
  last_number BIGINT NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS quyen_duyet_chung_tu (
  user_id BIGINT NOT NULL,
  permission VARCHAR(40) NOT NULL,
  PRIMARY KEY (user_id,permission),
  FOREIGN KEY (user_id) REFERENCES nguoi_dung(ma)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS tep_dinh_kem (
  id BIGINT NOT NULL AUTO_INCREMENT PRIMARY KEY,
  entity VARCHAR(40) NOT NULL,
  record_id BIGINT NOT NULL,
  actor_id BIGINT NOT NULL,
  file_name VARCHAR(180) NOT NULL,
  media_type VARCHAR(80) NOT NULL,
  content MEDIUMBLOB NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  KEY ix_record (entity,record_id,id),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
