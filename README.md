# eoto

**Enterprise Operations, To One.** — 一个大脑，跑通整家公司 / 万象业务，归一智控。

`eoto`（读作“伊奥托” / `ee-oh-toh`）是面向小企业的 AI 协同平台。`eoto` 提供 CRM、ERP 与经营财务三个独立子系统，每个子系统可以单独交付。上层主 Agent 从个人微信、企业微信、钉钉与飞书中获取业务数据，识别后录入对应的子系统。主 Agent 还负责跨子系统的问答、提醒与汇总。

## 产品矩阵

- **`eoto Link`**：交互入口与数据来源。接入钉钉、飞书与企业微信，并接收员工导入的个人微信消息。
- **`eoto Core`**：智能层。主 Agent 理解员工指令，识别业务数据，调度各子系统，并提供查询问答、主动提醒与经营简报。
- **`eoto Sales`**：CRM 子系统。管理线索、公海、客户、商机、跟进记录、商品、报价、合同与销售订单。
- **`eoto Flow`**：ERP 子系统。管理商品、库存与出库发货，支持实物履约与服务履约。
- **`eoto Cash`**：经营财务子系统。管理应收应付、收款登记、催款提醒、单笔订单毛利与现金流预测。
- **`eoto Studio`**：定制层。承载每个客户的业务规则、Prompt、流程与字段配置，不修改底层主干源码即可满足客户需求。

`eoto Sales`、`eoto Flow` 与 `eoto Cash` 是三个独立子系统，分别管理人、物与钱。每个子系统拥有独立数据库与子 Agent，只通过对外接口与外部交互。系统构成见 [系统整体架构](./docs/系统整体架构.md)。

## 仓库结构

本仓库采用单仓库结构，存放全部文档、接口定义与产品代码：

- `docs/`：战略、产品与架构文档。
- `spec/`：子系统的对外接口定义。
- `packages/`：各产品的代码包。

目录职责与代码包协作规则见 [仓库结构与代码组织规范](./docs/仓库结构与代码组织规范.md)。

## 项目文档

- [项目立项与战略决策纪要](./docs/项目立项与战略决策纪要.md)
- [品牌定位、品牌故事与产品矩阵命名体系](./docs/品牌定位与产品矩阵命名体系.md)
- [用户画像](./docs/用户画像.md)
- [系统整体架构](./docs/系统整体架构.md)
- [子系统功能板块设计](./docs/子系统功能板块设计.md)
- [同类软件调研](./docs/research/同类软件调研.md)
- [仓库结构与代码组织规范](./docs/仓库结构与代码组织规范.md)
- [统一术语表与经批准词汇库](./docs/standards/统一术语表.md)
- [文档写作规范（ASD-STE100 适配版）](./docs/standards/文档写作规范.md)
- [项目工作总规矩（AGENTS.md）](./AGENTS.md)

## 文档治理与规范校验

所有人类成员与 AI Agent 编写或修改 Markdown 文档时，必须遵守 `统一术语表.md` 与 `文档写作规范.md`。

编写或修改文档后，作者必须运行以下校验脚本。只有在项目负责人明确要求时，作者才调用文档规范守护者（`eoto-doc-steward`）审查术语与句法。

```bash
python3 .agents/plugins/eoto-doc-steward/skills/eoto-ste-writing/scripts/check_docs.py docs README.md AGENTS.md .agents/plugins/eoto-doc-steward/rules/AGENTS.md
```
