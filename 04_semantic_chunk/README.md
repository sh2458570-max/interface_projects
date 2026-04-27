# 04 semantic_chunk

主接口：`POST /api/data/semantic_chunk`

## 上下游

- 上游：`03_clean`
- 下游：`05_generate_qa`、`07_protocol_generate_rules`

## 启动

```bash
python app.py
```

默认端口：`6104`

## 说明

- 本项目复制自 `api_06_semantic_chunk`。
- 文档索引主入口已前移到 `02_upload_split`，上传文档时就会创建 PageIndex 索引。
- `POST /api/data/semantic_chunk` 默认不再重复创建文档索引；只有显式传 `config.build_doc_index=true` 才会附带重建。
- `POST /api/data/update_doc_index` 现已改为优先使用 `document_path` / `document_paths` 定位文档并重建索引。
