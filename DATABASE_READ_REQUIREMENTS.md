# 各接口数据库读取内容清单

本文档只保留每个接口实际需要读取的内容。

## 接口1：validate_protocol_files

不从数据库读取。

输入：
- `filepath`

说明：
- 调用方直接传文件路径即可。

---

## 接口2：upload_split

不从数据库读取。

输入：
- `filepath`

说明：
- 调用方直接传文件路径即可。

---

## 接口3：clean

输入：
- `dataset_id`
- `block_ids`

从数据库读取：
- `block_ids` 对应的块内容
- 块的基础信息与原始文本

建议读取字段：
- `block_id`
- `project_id`
- `file_name`
- `page_num`
- `content`
- `block_type`
- `metadata`
- `cleaned_content`

说明：
- 调用方传入数据集 ID 和待清洗块 ID 列表。
- 接口内部根据块 ID 从数据库取块内容后执行清洗。

---

## 接口4：semantic_chunk

输入：
- 上游记录 ID（用于定位数据）

从数据库读取：
- 该 ID 对应的块数据

建议读取字段：
- `block_id`
- `project_id`
- `dataset_id`
- `file_name`
- `page_num`
- `content`
- `block_type`
- `metadata`
- `cleaned_content`

说明：
- 接口4根据输入 ID 从数据库找到待分块的原始块数据。

---

## 接口5：generate_qa

输入：
- 上游记录 ID

从数据库读取：
- 该 ID 对应的语义块数据
- 必要时补充关联块内容

建议读取字段：
- `chunk_id`
- `project_id`
- `dataset_id`
- `source_block_ids`
- `semantic_type`
- `content_snapshot`
- `metadata`

必要时补读：
- `blocks.content`
- `blocks.metadata`

说明：
- 接口5根据输入 ID 从数据库读取语义块，再生成 QA。

---

## 接口6：extract_validate_qa

输入：
- `qa_id`

从数据库读取：
- QA 记录本身

建议读取字段：
- `qa_id`
- `question`
- `answer`
- `protocol_type`
- `source_block_ids`
- `qa_task_type`
- `conversion_mode`
- `conversion_formula`
- `source_field`
- `source_fields`
- `target_field`
- `concept_name`
- `formula_kind`
- `target_protocol_type`
- `target_message_code`
- `instruction`
- `extracted_info`
- `validation_result`

说明：
- 接口6只需要输入 `qa_id`，再从数据库查出对应 QA 内容做抽取与校验。

---

## 接口7：protocol_generate_rules

不从数据库读取业务内容。

输入：
- 路径

说明：
- 接口7按输入路径读取原协议 XML、目标协议 XML，以及相关路径型输入。
- 不要求通过数据库查业务记录。

---

## 接口8：code_generation

不从数据库读取业务内容。

输入：
- 路径

说明：
- 接口8按输入路径读取协议 XML、规则文件、配置文件并生成工程。
- 不要求通过数据库查业务记录。

---

## 接口9：finetune_runtime

输入：
- 基座模型路径
- 训练文件路径

从数据库读取：
- 可由数据库下发训练所需路径配置

建议读取字段：
- `base_model_path`
- `train_file_path`
- `preference_file_path`（如 ORPO / 偏好训练需要）
- `output_dir`
- `checkpoint_dir`
- `resume_from_checkpoint`

说明：
- 你当前明确需要的核心是：基座模型路径、训练文件路径。
- 如果后续涉及恢复训练，还需要 checkpoint 相关路径。

---

## 接口10：rule_evaluate

输入：
- 路径
- 模型配置

从数据库读取：
- 规则评估所需的模型配置
- 如需统一管理，也可从数据库读取规则文件路径和协议文件路径

建议读取字段：
- `source_protocol_dirs` 或对应路径记录
- `target_protocol_dir`
- `conversion_rules_json_path`
- `embedding_model` 或 embedding 服务配置
- `reranker_model` 或 reranker 服务配置
- `model_service_port` / `base_url`（如走服务）

说明：
- 接口10的核心输入是路径和模型配置。

---

## 最终口径汇总

| 接口 | 输入 | 从数据库读取 |
|---|---|---|
| 接口1 | `filepath` | 不读数据库 |
| 接口2 | `filepath` | 不读数据库 |
| 接口3 | `dataset_id` + `block_ids` | 读取块内容 |
| 接口4 | 上游记录 ID | 读取块数据 |
| 接口5 | 上游记录 ID | 读取语义块，必要时补读块内容 |
| 接口6 | `qa_id` | 读取 QA 记录 |
| 接口7 | 路径 | 不读数据库业务内容 |
| 接口8 | 路径 | 不读数据库业务内容 |
| 接口9 | 基座模型路径、训练文件路径 | 读取训练路径配置 |
| 接口10 | 路径、模型配置 | 读取评估模型配置 |
