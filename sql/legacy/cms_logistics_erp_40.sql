-- Mỗi nghiệp vụ có bảng và cột riêng; JSON chỉ còn trong nhật ký.
USE cms_logistics;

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
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS quyen_duyet_chung_tu (
  user_id BIGINT NOT NULL,
  permission VARCHAR(40) NOT NULL,
  PRIMARY KEY (user_id,permission),
  FOREIGN KEY (user_id) REFERENCES nguoi_dung(ma)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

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

CREATE TABLE IF NOT EXISTS quoc_gia (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  name VARCHAR(250) NOT NULL,
  description TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  CHECK (status IN ('ACTIVE','INACTIVE')),
  CHECK (CHAR_LENGTH(code)=2 AND code REGEXP '^[A-Z]{2}$')
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS don_vi_tinh (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  name VARCHAR(250) NOT NULL,
  description TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  CHECK (status IN ('ACTIVE','INACTIVE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS nhom_san_pham (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  name VARCHAR(250) NOT NULL,
  description TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  CHECK (status IN ('ACTIVE','INACTIVE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS quy_cach_dong_goi (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  name VARCHAR(250) NOT NULL,
  description TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  CHECK (status IN ('ACTIVE','INACTIVE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS uy_quyen_thuong_hieu (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  customer_id BIGINT NULL,
  brand VARCHAR(250) NOT NULL,
  grantor VARCHAR(250) NOT NULL,
  grantee VARCHAR(250) NOT NULL,
  exporter VARCHAR(250),
  importer VARCHAR(250),
  authorization_number VARCHAR(250) NOT NULL,
  valid_from DATE NOT NULL,
  valid_to DATE NOT NULL,
  note TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  KEY ix_customer(customer_id,id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  CHECK (status IN ('ACTIVE','INACTIVE')),
  CHECK (valid_to>=valid_from)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS san_pham (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  customer_id BIGINT NULL,
  name_vi VARCHAR(250) NOT NULL,
  name_en VARCHAR(250),
  hs_code VARCHAR(12),
  model VARCHAR(250),
  description TEXT,
  brand VARCHAR(250),
  declared_price_usd DECIMAL(18,2),
  country_code VARCHAR(140) NOT NULL,
  unit_code VARCHAR(140) NOT NULL,
  category_code VARCHAR(140) NOT NULL,
  package_type_code VARCHAR(140),
  clearance_date DATE,
  label TEXT,
  lot_code VARCHAR(100),
  brand_right_id BIGINT,
  active BOOLEAN NOT NULL,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  KEY ix_customer(customer_id,id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  FOREIGN KEY (country_code) REFERENCES quoc_gia(code),
  FOREIGN KEY (unit_code) REFERENCES don_vi_tinh(code),
  FOREIGN KEY (category_code) REFERENCES nhom_san_pham(code),
  FOREIGN KEY (package_type_code) REFERENCES quy_cach_dong_goi(code),
  FOREIGN KEY (brand_right_id) REFERENCES uy_quyen_thuong_hieu(id),
  CHECK (status IN ('DRAFT','DECLARED')),
  CHECK (hs_code IS NULL OR hs_code REGEXP '^[0-9]{6,12}$'),
  CHECK (declared_price_usd IS NULL OR declared_price_usd>=0),
  CHECK (status<>'DECLARED' OR (hs_code IS NOT NULL AND name_en IS NOT NULL AND declared_price_usd IS NOT
      NULL))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS don_mua_hang (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  customer_id BIGINT NOT NULL,
  kind VARCHAR(10) NOT NULL,
  note TEXT,
  resume_status VARCHAR(35),
  last_status_note TEXT,
  quote_cny_to_vnd DECIMAL(14,6),
  quote_purchasing_fee_vnd DECIMAL(18,2),
  quote_shipping_fee_vnd DECIMAL(18,2),
  quote_goods_cny DECIMAL(30,2),
  quote_goods_vnd DECIMAL(18,2),
  quote_total_vnd DECIMAL(18,2),
  quote_note TEXT,
  shipment_id BIGINT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  KEY ix_customer(customer_id,id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  FOREIGN KEY (shipment_id) REFERENCES don_hang(ma),
  UNIQUE KEY uq_primary_shipment(shipment_id),
  CHECK (status IN ('DRAFT','CHECK_RATE','QUOTED','SUBMITTED','WAIT_ACCOUNTANT','PURCHASED','SHOP_DISPATCHED',
      'CN_WAREHOUSE','VN_WAREHOUSE','RECEIVED','COMPLETED','ON_HOLD','CANCELLED')),
  CHECK (kind IN ('QUOTE','ORDER')),
  CHECK (quote_cny_to_vnd IS NULL OR quote_cny_to_vnd>0),
  CHECK (quote_total_vnd IS NULL OR quote_total_vnd>=0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS theo_doi_mua_hang (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  customer_id BIGINT NOT NULL,
  purchase_id BIGINT NOT NULL,
  tracking_code VARCHAR(100) NOT NULL,
  carrier VARCHAR(250) NOT NULL,
  tracking_status VARCHAR(250) NOT NULL,
  occurred_at DATETIME(6) NOT NULL,
  location VARCHAR(250),
  note TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  KEY ix_customer(customer_id,id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  KEY ix_parent(purchase_id),
  FOREIGN KEY (purchase_id) REFERENCES don_mua_hang(id),
  CHECK (status IN ('RECORDED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS bang_phi_lcc (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  vehicle VARCHAR(30) NOT NULL,
  amount_vnd DECIMAL(18,2) NOT NULL,
  effective_date DATE NOT NULL,
  note TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  UNIQUE KEY uq_lcc_version(vehicle,effective_date),
  CHECK (status IN ('ACTIVE','INACTIVE')),
  CHECK (vehicle IN ('TRUCK_13M','TRUCK_17M','CONTAINER_40','CONTAINER_20')),
  CHECK (amount_vnd>=0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS doi_tac (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  customer_id BIGINT NULL,
  name VARCHAR(250) NOT NULL,
  english_name VARCHAR(250),
  contact VARCHAR(250),
  phone VARCHAR(250),
  partner_type VARCHAR(30) NOT NULL,
  tax_code VARCHAR(250),
  address TEXT,
  english_address TEXT,
  note TEXT,
  sale_id BIGINT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  KEY ix_customer(customer_id,id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  FOREIGN KEY (sale_id) REFERENCES nguoi_dung(ma),
  CHECK (status IN ('ACTIVE','INACTIVE')),
  CHECK (partner_type IN ('EXPORTER','IMPORTER','CUSTOMS_BROKER','CARRIER','OTHER'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS thong_tin_xuat_hoa_don (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  customer_id BIGINT NOT NULL,
  name VARCHAR(250) NOT NULL,
  party_type VARCHAR(15) NOT NULL,
  tax_code VARCHAR(250),
  identity_number VARCHAR(250),
  representative VARCHAR(250),
  district VARCHAR(250),
  address TEXT NOT NULL,
  note TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  KEY ix_customer(customer_id,id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  CHECK (status IN ('ACTIVE','INACTIVE')),
  CHECK (party_type IN ('COMPANY','INDIVIDUAL')),
  CHECK ((party_type='COMPANY' AND tax_code IS NOT NULL) OR (party_type='INDIVIDUAL' AND (tax_code IS NOT
      NULL OR identity_number IS NOT NULL)))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hop_dong (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  customer_id BIGINT NOT NULL,
  invoice_customer_id BIGINT NOT NULL,
  title VARCHAR(250) NOT NULL,
  issued_on DATE NOT NULL,
  valid_until DATE,
  terms TEXT NOT NULL,
  issuer_name VARCHAR(250) NOT NULL,
  issuer_tax_code VARCHAR(250),
  issuer_address TEXT,
  note TEXT,
  last_status_note TEXT,
  signed_attachment_id BIGINT,
  published_attachment_id BIGINT,
  customer_attachment_id BIGINT,
  customer_snapshot_name VARCHAR(250),
  customer_snapshot_party_type VARCHAR(15),
  customer_snapshot_tax_code VARCHAR(250),
  customer_snapshot_representative VARCHAR(250),
  customer_snapshot_address TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  KEY ix_customer(customer_id,id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  KEY ix_parent(invoice_customer_id),
  FOREIGN KEY (invoice_customer_id) REFERENCES thong_tin_xuat_hoa_don(id),
  FOREIGN KEY (signed_attachment_id) REFERENCES tep_dinh_kem(id),
  FOREIGN KEY (published_attachment_id) REFERENCES tep_dinh_kem(id),
  FOREIGN KEY (customer_attachment_id) REFERENCES tep_dinh_kem(id),
  CHECK (status IN ('DRAFT','PENDING_SALES_APPROVAL','SALES_APPROVED','DIRECTOR_SIGNED','SENT_TO_CUSTOMER',
      'CUSTOMER_RETURNED','ACCOUNTING_RECEIVED','ARCHIVED','CANCELLED')),
  CHECK (valid_until IS NULL OR valid_until>=issued_on)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS to_khai_hai_quan (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  customer_id BIGINT NOT NULL,
  lot_code VARCHAR(100) NOT NULL,
  clearance_date DATE NOT NULL,
  exporter_id BIGINT NOT NULL,
  importer_id BIGINT NOT NULL,
  usd_to_vnd DECIMAL(14,6) NOT NULL,
  freight_usd DECIMAL(18,2) NOT NULL,
  insurance_usd DECIMAL(18,2) NOT NULL,
  lcc_vnd DECIMAL(18,2) NOT NULL,
  note TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  KEY ix_customer(customer_id,id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  FOREIGN KEY (exporter_id) REFERENCES doi_tac(id),
  FOREIGN KEY (importer_id) REFERENCES doi_tac(id),
  CHECK (status IN ('CLEARED')),
  CHECK (usd_to_vnd>0),
  CHECK (freight_usd>=0 AND insurance_usd>=0 AND lcc_vnd>=0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hoa_don (
  id BIGINT NOT NULL PRIMARY KEY,
  code VARCHAR(140) NOT NULL UNIQUE,
  status VARCHAR(35) NOT NULL,
  actor_id BIGINT NOT NULL,
  customer_id BIGINT NOT NULL,
  contract_id BIGINT NOT NULL,
  note TEXT,
  last_status_note TEXT,
  official_number VARCHAR(100),
  issued_on DATE,
  official_attachment_id BIGINT,
  published_attachment_id BIGINT,
  customer_snapshot_name VARCHAR(250),
  customer_snapshot_party_type VARCHAR(15),
  customer_snapshot_tax_code VARCHAR(250),
  customer_snapshot_representative VARCHAR(250),
  customer_snapshot_address TEXT,
  created_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  FOREIGN KEY (actor_id) REFERENCES nguoi_dung(ma),
  KEY ix_customer(customer_id,id),
  FOREIGN KEY (customer_id) REFERENCES khach_hang(ma),
  KEY ix_parent(contract_id),
  FOREIGN KEY (contract_id) REFERENCES hop_dong(id),
  FOREIGN KEY (official_attachment_id) REFERENCES tep_dinh_kem(id),
  FOREIGN KEY (published_attachment_id) REFERENCES tep_dinh_kem(id),
  UNIQUE KEY uq_official_number(official_number),
  CHECK (status IN ('WAITING','DRAFT','SALES_REVIEW','SALES_APPROVED','DIRECTOR_APPROVED','OFFICIAL',
      'SENT_TO_CUSTOMER','RETURNED_TO_ACCOUNTING','COMPLETED','CANCELLED'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS chi_tiet_don_mua (
  purchase_id BIGINT NOT NULL,
  line_no INT NOT NULL,
  product_id BIGINT,
  name VARCHAR(250) NOT NULL,
  quantity INT NOT NULL,
  unit_price_cny DECIMAL(18,2) NOT NULL,
  note TEXT,
  PRIMARY KEY (purchase_id,line_no),
  FOREIGN KEY (purchase_id) REFERENCES don_mua_hang(id) ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES san_pham(id),
  CHECK (quantity>0),
  CHECK (unit_price_cny>=0)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS chi_tiet_to_khai (
  customs_id BIGINT NOT NULL,
  line_no INT NOT NULL,
  product_id BIGINT,
  name VARCHAR(250) NOT NULL,
  name_en VARCHAR(250) NOT NULL,
  hs_code VARCHAR(12) NOT NULL,
  unit_code VARCHAR(140) NOT NULL,
  model VARCHAR(250),
  quantity INT NOT NULL,
  unit_value_usd DECIMAL(18,2) NOT NULL,
  import_duty_pct DECIMAL(7,4) NOT NULL,
  vat_pct DECIMAL(7,4) NOT NULL,
  goods_usd DECIMAL(18,2) NOT NULL,
  allocated_freight_insurance_usd DECIMAL(18,2) NOT NULL,
  customs_value_vnd DECIMAL(18,2) NOT NULL,
  import_duty_vnd DECIMAL(18,2) NOT NULL,
  vat_vnd DECIMAL(18,2) NOT NULL,
  PRIMARY KEY (customs_id,line_no),
  FOREIGN KEY (customs_id) REFERENCES to_khai_hai_quan(id) ON DELETE CASCADE,
  FOREIGN KEY (product_id) REFERENCES san_pham(id),
  FOREIGN KEY (unit_code) REFERENCES don_vi_tinh(code),
  CHECK (hs_code REGEXP '^[0-9]{6,12}$'),
  CHECK (quantity>0),
  CHECK (unit_value_usd>=0),
  CHECK (import_duty_pct BETWEEN 0 AND 100),
  CHECK (vat_pct BETWEEN 0 AND 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS chi_tiet_hoa_don (
  invoice_id BIGINT NOT NULL,
  line_no INT NOT NULL,
  description VARCHAR(250) NOT NULL,
  quantity INT NOT NULL,
  unit_price_vnd DECIMAL(18,2) NOT NULL,
  vat_pct DECIMAL(7,4) NOT NULL,
  PRIMARY KEY (invoice_id,line_no),
  FOREIGN KEY (invoice_id) REFERENCES hoa_don(id) ON DELETE CASCADE,
  CHECK (quantity>0),
  CHECK (unit_price_vnd>=0),
  CHECK (vat_pct BETWEEN 0 AND 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hoa_don_to_khai (
  invoice_id BIGINT NOT NULL,
  line_no INT NOT NULL,
  customs_id BIGINT NOT NULL,
  number VARCHAR(140) NOT NULL,
  lot_code VARCHAR(100) NOT NULL,
  snapshot_customs_value_vnd DECIMAL(18,2) NOT NULL,
  snapshot_import_duty_vnd DECIMAL(18,2) NOT NULL,
  snapshot_vat_vnd DECIMAL(18,2) NOT NULL,
  snapshot_tax_vnd DECIMAL(18,2) NOT NULL,
  snapshot_lcc_vnd DECIMAL(18,2) NOT NULL,
  snapshot_tax_plus_lcc_vnd DECIMAL(18,2) NOT NULL,
  snapshot_goods_usd DECIMAL(18,2) NOT NULL,
  PRIMARY KEY (invoice_id,line_no),
  FOREIGN KEY (invoice_id) REFERENCES hoa_don(id) ON DELETE CASCADE,
  FOREIGN KEY (customs_id) REFERENCES to_khai_hai_quan(id),
  UNIQUE KEY uq_invoice_customs(invoice_id,customs_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;


-- Chỉ dựng response API từ cột/bảng riêng, view không lưu dữ liệu.
CREATE OR REPLACE VIEW v_du_lieu_nghiep_vu AS
SELECT 'catalog' AS entity,t.id,CONCAT('COUNTRY:',t.code) AS code,t.status,CAST(NULL AS SIGNED) AS
    customer_id,CAST(NULL AS SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('kind','COUNTRY','entry_code',t.code,
    'name',t.name,'description',t.description,'active',JSON_EXTRACT(IF(t.status='ACTIVE','true','false'),
    '$')) AS data,t.created_at,t.updated_at FROM quoc_gia t
UNION ALL
SELECT 'catalog' AS entity,t.id,CONCAT('UNIT:',t.code) AS code,t.status,CAST(NULL AS SIGNED) AS customer_id,
    CAST(NULL AS SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('kind','UNIT','entry_code',t.code,'name',t.name,
    'description',t.description,'active',JSON_EXTRACT(IF(t.status='ACTIVE','true','false'),'$')) AS data,
    t.created_at,t.updated_at FROM don_vi_tinh t
UNION ALL
SELECT 'catalog' AS entity,t.id,CONCAT('CATEGORY:',t.code) AS code,t.status,CAST(NULL AS SIGNED) AS
    customer_id,CAST(NULL AS SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('kind','CATEGORY','entry_code',
    t.code,'name',t.name,'description',t.description,'active',JSON_EXTRACT(IF(t.status='ACTIVE','true',
    'false'),'$')) AS data,t.created_at,t.updated_at FROM nhom_san_pham t
UNION ALL
SELECT 'catalog' AS entity,t.id,CONCAT('PACKAGE_TYPE:',t.code) AS code,t.status,CAST(NULL AS SIGNED) AS
    customer_id,CAST(NULL AS SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('kind','PACKAGE_TYPE','entry_code',
    t.code,'name',t.name,'description',t.description,'active',JSON_EXTRACT(IF(t.status='ACTIVE','true',
    'false'),'$')) AS data,t.created_at,t.updated_at FROM quy_cach_dong_goi t
UNION ALL
SELECT 'brand_rights' AS entity,t.id,t.code AS code,t.status,t.customer_id AS customer_id,CAST(NULL AS
    SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('brand',t.brand,'grantor',t.grantor,'grantee',t.grantee,
    'exporter',t.exporter,'importer',t.importer,'authorization_number',t.authorization_number,'valid_from',
    t.valid_from,'valid_to',t.valid_to,'note',t.note,'active',JSON_EXTRACT(IF(t.status='ACTIVE','true',
    'false'),'$')) AS data,t.created_at,t.updated_at FROM uy_quyen_thuong_hieu t
UNION ALL
SELECT 'products' AS entity,t.id,t.code AS code,t.status,t.customer_id AS customer_id,CAST(NULL AS SIGNED) AS
    parent_id,t.actor_id,JSON_OBJECT('name_vi',t.name_vi,'name_en',t.name_en,'hs_code',t.hs_code,'model',
    t.model,'description',t.description,'brand',t.brand,'declared_price_usd',CAST(t.declared_price_usd AS
    CHAR),'country_code',t.country_code,'unit_code',t.unit_code,'category_code',t.category_code,
    'package_type_code',t.package_type_code,'clearance_date',t.clearance_date,'label',t.label,'lot_code',
    t.lot_code,'brand_right_id',t.brand_right_id,'active',JSON_EXTRACT(IF(t.active,'true','false'),'$'),
    'declaration_status',t.status) AS data,t.created_at,t.updated_at FROM san_pham t
UNION ALL
SELECT 'purchase_orders' AS entity,t.id,t.code AS code,t.status,t.customer_id AS customer_id,CAST(NULL AS
    SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('kind',t.kind,'note',t.note,'resume_status',t.resume_status,
    'last_status_note',t.last_status_note,'quote',IF(t.quote_cny_to_vnd IS NULL,NULL,JSON_OBJECT('cny_to_vnd',
    CAST(t.quote_cny_to_vnd AS CHAR),'purchasing_fee_vnd',CAST(t.quote_purchasing_fee_vnd AS CHAR),
    'shipping_fee_vnd',CAST(t.quote_shipping_fee_vnd AS CHAR),'goods_cny',CAST(t.quote_goods_cny AS CHAR),
    'goods_vnd',CAST(t.quote_goods_vnd AS CHAR),'total_vnd',CAST(t.quote_total_vnd AS CHAR),'note',
    t.quote_note)),'items',COALESCE((SELECT JSON_ARRAYAGG(JSON_OBJECT('product_id',l.product_id,'name',l.name,
    'quantity',l.quantity,'unit_price_cny',CAST(l.unit_price_cny AS CHAR),'note',l.note)) OVER (ORDER BY
    l.line_no ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) FROM chi_tiet_don_mua l WHERE
    l.purchase_id=t.id LIMIT 1),JSON_ARRAY())) AS data,t.created_at,t.updated_at FROM don_mua_hang t
UNION ALL
SELECT 'purchase_tracking' AS entity,t.id,t.code AS code,t.status,t.customer_id AS customer_id,t.purchase_id
    AS parent_id,t.actor_id,JSON_OBJECT('tracking_code',t.tracking_code,'carrier',t.carrier,'status',
    t.tracking_status,'occurred_at',CONCAT(IF(MICROSECOND(t.occurred_at)=0,DATE_FORMAT(t.occurred_at,
    '%Y-%m-%dT%H:%i:%s'),DATE_FORMAT(t.occurred_at,'%Y-%m-%dT%H:%i:%s.%f')),'+00:00'),'location',t.location,
    'note',t.note) AS data,t.created_at,t.updated_at FROM theo_doi_mua_hang t
UNION ALL
SELECT 'lcc_fees' AS entity,t.id,t.code AS code,t.status,CAST(NULL AS SIGNED) AS customer_id,CAST(NULL AS
    SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('vehicle',t.vehicle,'amount_vnd',CAST(t.amount_vnd AS CHAR),
    'effective_date',t.effective_date,'note',t.note) AS data,t.created_at,t.updated_at FROM bang_phi_lcc t
UNION ALL
SELECT 'trade_partners' AS entity,t.id,t.code AS code,t.status,t.customer_id AS customer_id,CAST(NULL AS
    SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('name',t.name,'english_name',t.english_name,'contact',
    t.contact,'phone',t.phone,'partner_type',t.partner_type,'tax_code',t.tax_code,'address',t.address,
    'english_address',t.english_address,'note',t.note,'sale_id',t.sale_id,'active',
    JSON_EXTRACT(IF(t.status='ACTIVE','true','false'),'$')) AS data,t.created_at,t.updated_at FROM doi_tac t
UNION ALL
SELECT 'invoice_customers' AS entity,t.id,t.code AS code,t.status,t.customer_id AS customer_id,CAST(NULL AS
    SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('name',t.name,'party_type',t.party_type,'tax_code',t.tax_code,
    'identity_number',t.identity_number,'representative',t.representative,'district',t.district,'address',
    t.address,'note',t.note,'active',JSON_EXTRACT(IF(t.status='ACTIVE','true','false'),'$')) AS data,
    t.created_at,t.updated_at FROM thong_tin_xuat_hoa_don t
UNION ALL
SELECT 'contracts' AS entity,t.id,t.code AS code,t.status,t.customer_id AS customer_id,t.invoice_customer_id
    AS parent_id,t.actor_id,JSON_OBJECT('title',t.title,'issued_on',t.issued_on,'valid_until',t.valid_until,
    'terms',t.terms,'issuer_name',t.issuer_name,'issuer_tax_code',t.issuer_tax_code,'issuer_address',
    t.issuer_address,'note',t.note,'last_status_note',t.last_status_note,'signed_attachment_id',
    t.signed_attachment_id,'published_attachment_id',t.published_attachment_id,'customer_attachment_id',
    t.customer_attachment_id,'invoice_customer',JSON_OBJECT('name',t.customer_snapshot_name,'party_type',
    t.customer_snapshot_party_type,'tax_code',t.customer_snapshot_tax_code,'representative',
    t.customer_snapshot_representative,'address',t.customer_snapshot_address)) AS data,t.created_at,
    t.updated_at FROM hop_dong t
UNION ALL
SELECT 'customs_entries' AS entity,t.id,t.code AS code,t.status,t.customer_id AS customer_id,CAST(NULL AS
    SIGNED) AS parent_id,t.actor_id,JSON_OBJECT('lot_code',t.lot_code,'clearance_date',t.clearance_date,
    'exporter_id',t.exporter_id,'importer_id',t.importer_id,'usd_to_vnd',CAST(t.usd_to_vnd AS CHAR),
    'freight_usd',CAST(t.freight_usd AS CHAR),'insurance_usd',CAST(t.insurance_usd AS CHAR),'lcc_vnd',
    CAST(t.lcc_vnd AS CHAR),'note',t.note,'items',COALESCE((SELECT JSON_ARRAYAGG(JSON_OBJECT('product_id',
    l.product_id,'name',l.name,'name_en',l.name_en,'hs_code',l.hs_code,'unit_code',l.unit_code,'model',
    l.model,'quantity',l.quantity,'unit_value_usd',CAST(l.unit_value_usd AS CHAR),'import_duty_pct',
    CAST(l.import_duty_pct AS CHAR),'vat_pct',CAST(l.vat_pct AS CHAR))) OVER (ORDER BY l.line_no ROWS BETWEEN
    UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) FROM chi_tiet_to_khai l WHERE l.customs_id=t.id LIMIT 1),
    JSON_ARRAY()),'valuation',JSON_OBJECT('estimated',JSON_EXTRACT(IF(TRUE,'true','false'),'$'),'items',
    COALESCE((SELECT JSON_ARRAYAGG(JSON_OBJECT('name',l.name,'goods_usd',CAST(l.goods_usd AS CHAR),
    'allocated_freight_insurance_usd',CAST(l.allocated_freight_insurance_usd AS CHAR),'customs_value_vnd',
    CAST(l.customs_value_vnd AS CHAR),'import_duty_vnd',CAST(l.import_duty_vnd AS CHAR),'vat_vnd',
    CAST(l.vat_vnd AS CHAR))) OVER (ORDER BY l.line_no ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED
    FOLLOWING) FROM chi_tiet_to_khai l WHERE l.customs_id=t.id LIMIT 1),JSON_ARRAY()),'totals',
    JSON_OBJECT('customs_value_vnd',CAST(COALESCE((SELECT SUM(l.customs_value_vnd) FROM chi_tiet_to_khai l
    WHERE l.customs_id=t.id),0.00) AS CHAR),'import_duty_vnd',CAST(COALESCE((SELECT SUM(l.import_duty_vnd)
    FROM chi_tiet_to_khai l WHERE l.customs_id=t.id),0.00) AS CHAR),'vat_vnd',CAST(COALESCE((SELECT
    SUM(l.vat_vnd) FROM chi_tiet_to_khai l WHERE l.customs_id=t.id),0.00) AS CHAR),'tax_vnd',
    CAST((COALESCE((SELECT SUM(l.import_duty_vnd) FROM chi_tiet_to_khai l WHERE l.customs_id=t.id),
    0.00)+COALESCE((SELECT SUM(l.vat_vnd) FROM chi_tiet_to_khai l WHERE l.customs_id=t.id),0.00)) AS CHAR),
    'lcc_vnd',CAST(t.lcc_vnd AS CHAR),'tax_plus_lcc_vnd',CAST((COALESCE((SELECT SUM(l.import_duty_vnd) FROM
    chi_tiet_to_khai l WHERE l.customs_id=t.id),0.00)+COALESCE((SELECT SUM(l.vat_vnd) FROM chi_tiet_to_khai l
    WHERE l.customs_id=t.id),0.00)+t.lcc_vnd) AS CHAR),'goods_usd',CAST(COALESCE((SELECT SUM(l.goods_usd)
    FROM chi_tiet_to_khai l WHERE l.customs_id=t.id),0.00) AS CHAR)))) AS data,t.created_at,t.updated_at FROM
    to_khai_hai_quan t
UNION ALL
SELECT 'invoices' AS entity,t.id,t.code AS code,t.status,t.customer_id AS customer_id,t.contract_id AS
    parent_id,t.actor_id,JSON_OBJECT('note',t.note,'last_status_note',t.last_status_note,'official_number',
    t.official_number,'issued_on',t.issued_on,'official_attachment_id',t.official_attachment_id,
    'published_attachment_id',t.published_attachment_id,'invoice_customer',JSON_OBJECT('name',
    t.customer_snapshot_name,'party_type',t.customer_snapshot_party_type,'tax_code',
    t.customer_snapshot_tax_code,'representative',t.customer_snapshot_representative,'address',
    t.customer_snapshot_address),'items',COALESCE((SELECT JSON_ARRAYAGG(JSON_OBJECT('description',
    l.description,'quantity',l.quantity,'unit_price_vnd',CAST(l.unit_price_vnd AS CHAR),'vat_pct',
    CAST(l.vat_pct AS CHAR))) OVER (ORDER BY l.line_no ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED
    FOLLOWING) FROM chi_tiet_hoa_don l WHERE l.invoice_id=t.id LIMIT 1),JSON_ARRAY()),'totals',
    JSON_OBJECT('subtotal_vnd',CAST(COALESCE((SELECT SUM(ROUND(l.quantity*l.unit_price_vnd,2)) FROM
    chi_tiet_hoa_don l WHERE l.invoice_id=t.id),0.00) AS CHAR),'vat_vnd',CAST(COALESCE((SELECT
    SUM(ROUND(ROUND(l.quantity*l.unit_price_vnd,2)*l.vat_pct/100,2)) FROM chi_tiet_hoa_don l WHERE
    l.invoice_id=t.id),0.00) AS CHAR),'total_vnd',CAST((COALESCE((SELECT
    SUM(ROUND(l.quantity*l.unit_price_vnd,2)) FROM chi_tiet_hoa_don l WHERE l.invoice_id=t.id),
    0.00)+COALESCE((SELECT SUM(ROUND(ROUND(l.quantity*l.unit_price_vnd,2)*l.vat_pct/100,2)) FROM
    chi_tiet_hoa_don l WHERE l.invoice_id=t.id),0.00)) AS CHAR)),'customs_entry_ids',COALESCE((SELECT
    JSON_ARRAYAGG(l.customs_id) OVER (ORDER BY l.line_no ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED
    FOLLOWING) FROM hoa_don_to_khai l WHERE l.invoice_id=t.id LIMIT 1),JSON_ARRAY()),'reference_snapshot',
    COALESCE((SELECT JSON_ARRAYAGG(JSON_OBJECT('id',l.customs_id,'number',l.number,'lot_code',l.lot_code,
    'valuation',JSON_OBJECT('customs_value_vnd',CAST(l.snapshot_customs_value_vnd AS CHAR),'import_duty_vnd',
    CAST(l.snapshot_import_duty_vnd AS CHAR),'vat_vnd',CAST(l.snapshot_vat_vnd AS CHAR),'tax_vnd',
    CAST(l.snapshot_tax_vnd AS CHAR),'lcc_vnd',CAST(l.snapshot_lcc_vnd AS CHAR),'tax_plus_lcc_vnd',
    CAST(l.snapshot_tax_plus_lcc_vnd AS CHAR),'goods_usd',CAST(l.snapshot_goods_usd AS CHAR)))) OVER (ORDER
    BY l.line_no ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) FROM hoa_don_to_khai l WHERE
    l.invoice_id=t.id LIMIT 1),JSON_ARRAY())) AS data,t.created_at,t.updated_at FROM hoa_don t;
