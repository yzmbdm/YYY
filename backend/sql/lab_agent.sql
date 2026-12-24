-- 智能实验室预约系统 MySQL 8.0 建库脚本
-- 若使用默认 SQLite，此文件仅作结构参考，系统会自动建表并写入演示数据。
CREATE DATABASE IF NOT EXISTS lab_agent DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE lab_agent;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(64) NOT NULL UNIQUE COMMENT '用户名',
  email VARCHAR(128) NOT NULL UNIQUE COMMENT '邮箱',
  password_hash VARCHAR(256) NOT NULL,
  real_name VARCHAR(64) NOT NULL DEFAULT '',
  phone VARCHAR(32) NOT NULL DEFAULT '',
  student_id VARCHAR(64) NOT NULL DEFAULT '',
  avatar VARCHAR(256) NOT NULL DEFAULT '',
  role VARCHAR(16) NOT NULL DEFAULT 'student' COMMENT 'student/admin',
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_users_username (username), INDEX idx_users_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS labs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(128) NOT NULL COMMENT '实验室名称',
  code VARCHAR(64) NOT NULL UNIQUE COMMENT '实验室编号',
  location VARCHAR(128) NOT NULL DEFAULT '',
  capacity INT NOT NULL DEFAULT 30,
  open_time VARCHAR(16) NOT NULL DEFAULT '08:00',
  close_time VARCHAR(16) NOT NULL DEFAULT '22:00',
  description TEXT,
  cover VARCHAR(256) NOT NULL DEFAULT '',
  status TINYINT NOT NULL DEFAULT 1 COMMENT '1启用 0停用',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_labs_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS equipments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  lab_id INT NOT NULL,
  name VARCHAR(128) NOT NULL,
  code VARCHAR(64) NOT NULL UNIQUE,
  model VARCHAR(128) NOT NULL DEFAULT '',
  quantity INT NOT NULL DEFAULT 1,
  status TINYINT NOT NULL DEFAULT 1,
  description TEXT,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_eq_lab (lab_id), INDEX idx_eq_name (name),
  CONSTRAINT fk_eq_lab FOREIGN KEY (lab_id) REFERENCES labs(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS bookings (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  lab_id INT NOT NULL,
  equipment_id INT NULL,
  booking_date VARCHAR(16) NOT NULL COMMENT 'YYYY-MM-DD',
  start_time VARCHAR(16) NOT NULL COMMENT 'HH:MM',
  end_time VARCHAR(16) NOT NULL COMMENT 'HH:MM',
  purpose VARCHAR(256) NOT NULL DEFAULT '',
  status VARCHAR(16) NOT NULL DEFAULT 'pending' COMMENT 'pending/approved/rejected/cancelled',
  review_note VARCHAR(256) NOT NULL DEFAULT '',
  reviewed_by INT NULL,
  reviewed_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  INDEX idx_booking_user (user_id), INDEX idx_booking_lab (lab_id),
  INDEX idx_booking_date (booking_date), INDEX idx_booking_status (status),
  CONSTRAINT fk_booking_user FOREIGN KEY (user_id) REFERENCES users(id),
  CONSTRAINT fk_booking_lab FOREIGN KEY (lab_id) REFERENCES labs(id),
  CONSTRAINT fk_booking_eq FOREIGN KEY (equipment_id) REFERENCES equipments(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
