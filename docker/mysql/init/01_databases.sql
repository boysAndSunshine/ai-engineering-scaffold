-- 首次启动建库（MySQL 8.0）；已存在则跳过
-- 项目 A：ai_assistant（会话/消息/用户）；项目 B：rag_kb（知识库/文档/切片）
CREATE DATABASE IF NOT EXISTS ai_assistant
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

CREATE DATABASE IF NOT EXISTS rag_kb
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
