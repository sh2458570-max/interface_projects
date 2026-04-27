# 统一测试数据包

该目录集中保存接口测试所需的示例数据，避免 PDF、XML、规则 JSON、端口配置 JSON 分散在不同位置。

## 目录结构

- `pdf/MIL-STD-6016D_J12_excerpt.pdf`
  - 真实 PDF 示例，适合接口 1-6 的文档处理链路测试。
- `source_protocols/temp_sensor.xml`
  - 源协议 XML。
- `target_protocols/temp_report.xml`
  - 目标协议 XML。
- `config/07_protocol_generate_rules.json`
  - 规则文件示例，可直接作为接口 8 的 `conversion_rules_json` 输入。
- `config/port_config.json`
  - 接口 8 运行时端口与过滤配置示例。
- `config/conversion_matrix.json`
  - 转换矩阵示例。

## 使用说明

- 如果测试接口 1-6：
  - 直接使用 `pdf/` 目录下的 PDF。
- 如果测试接口 7-8：
  - 使用 `source_protocols/`、`target_protocols/` 和 `config/` 目录下的 XML/JSON。
- 当前这个测试包是“统一收纳”，不是强制要求 PDF 与 XML 来自同一协议案例。
  - PDF 主要用于前半链路文档处理测试。
  - XML 和 JSON 主要用于接口 7/8 规则生成与代码生成测试。
