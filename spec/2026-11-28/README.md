# eoto 契约版本 2026-11-28

本文档说明契约版本 2026-11-28 的范围、文件结构、通用约定与交互方式。本版本是 `eoto` 的首个契约版本。

> [!CAUTION]
> **本版本的状态为草案。** 架构师审查批准后，本版本才正式发布。正式发布前，研发团队严禁据此启动并行开发。

---

## 一、版本信息

| 项目 | 内容 |
| :--- | :--- |
| 契约版本 | 2026-11-28 |
| 状态 | 草案 |
| 覆盖范围 | 第一版的 20 个 P0 功能 |
| 依据文档 | [第一版用户故事与验收标准](../../docs/用户故事与验收标准.md)、[子系统功能板块设计](../../docs/子系统功能板块设计.md)、[项目立项与战略决策纪要](../../docs/项目立项与战略决策纪要.md) |

正式发布时，如果批准日期不是 2026-11-28，架构师将本目录重命名为批准日期。

---

## 二、文件清单

| 文件 | 格式 | 内容 |
| :--- | :--- | :--- |
| `schemas/common.schema.json` | JSON Schema 2020-12 | 标识、金额、时间、审计、错误与分页等通用定义 |
| `schemas/core.schema.json` | JSON Schema 2020-12 | `eoto Core` 持有的员工、部门、开通配置、文件、token 声明、人工确认请求、答复草稿、AI 生成消息记录与存量数据导入 |
| `schemas/sales.schema.json` | JSON Schema 2020-12 | CRM 子系统持有的客户、特殊事项、合同、销售订单与续费 |
| `schemas/flow.schema.json` | JSON Schema 2020-12 | ERP 子系统持有的商品、采购订单、服务计划、服务任务、服务负责人与纳税申报状态同步 |
| `schemas/cash.schema.json` | JSON Schema 2020-12 | 经营财务子系统持有的回款计划、应收、资金流水、资金登记申请、期初欠费与欠费状态 |
| `schemas/link.schema.json` | JSON Schema 2020-12 | `eoto Link` 持有的消息模板、外发消息、客户消息、员工通知与审批任务 |
| `openapi/shared.yaml` | OpenAPI 3.1 | 共享的认证方式、请求头、分页参数与错误响应 |
| `openapi/core.yaml` | OpenAPI 3.1 | `eoto Core` 的对外接口，包括认证与文件存储 |
| `openapi/sales.yaml` | OpenAPI 3.1 | CRM 子系统的对外接口 |
| `openapi/flow.yaml` | OpenAPI 3.1 | ERP 子系统的对外接口 |
| `openapi/cash.yaml` | OpenAPI 3.1 | 经营财务子系统的对外接口 |
| `openapi/link.yaml` | OpenAPI 3.1 | `eoto Link` 的对外接口 |
| `events/asyncapi.yaml` | AsyncAPI 3.0 | 16 个领域事件与事件信封 |

---

## 三、通用约定

### 1. 契约格式

本版本使用以下格式定义对外接口：

- **数据模型**：JSON Schema 2020-12。
- **API**：OpenAPI 3.1。
- **领域事件**：AsyncAPI 3.0。
- **MCP 工具**：OpenAPI 操作上的 `x-mcp-tool` 字段标注工具名称。代码包从标注的操作生成 MCP 工具定义。

代码包必须从本目录生成接口定义。严禁手写与本目录不一致的接口定义。

### 2. 标识

所有业务对象的 ID 使用类型前缀加 ULID，例如 `cus_` 表示客户，`so_` 表示销售订单。完整前缀见 `schemas/common.schema.json`。

### 3. 金额、日期与时间

系统按以下规则表示金额、日期与时间：

- **金额**：使用 `Money` 对象。`amount` 为整数，单位为分。第一版只支持人民币。
- **业务日期**：格式为 `YYYY-MM-DD`，按 Asia/Shanghai 时区计算。
- **时间戳**：使用 RFC 3339 格式，必须包含时区。
- **服务月份**：格式为 `YYYY-MM`。

### 4. 请求头

每个 API 请求按以下规则携带请求头：

| 请求头 | 是否必填 | 说明 |
| :--- | :--- | :--- |
| `Authorization` | 必填 | 服务 token，格式为 `Bearer <token>` |
| `X-Eoto-Tenant-Id` | 必填 | 客户企业（租户）ID |
| `X-Eoto-Employee-Token` | 员工发起时必填 | 员工 token。主 Agent 代员工发起操作时也必须携带 |
| `X-Eoto-Actor-Source` | 写操作必填 | 数据来源，例如对话、导入或同步 |
| `Idempotency-Key` | 写操作必填 | 幂等键。相同键的重复请求返回首次结果 |

### 5. 认证

> [!CAUTION]
> **严禁接口提供方信任请求中明文传递的员工 ID 或用户角色。** 提供方必须从已验签的员工 token 中读取员工 ID、租户 ID 与用户角色。

系统使用两类 token，两类 token 都由 `eoto Core` 签发：

| token | 获取方式 | 默认有效期 | 用途 |
| :--- | :--- | :--- | :--- |
| 服务 token | 子系统使用客户端凭证调用 `issueServiceToken` | 15 分钟 | 证明调用方子系统的身份 |
| 员工 token | `eoto Link` 校验协同入口平台的免登身份码后调用 `createEmployeeSession` | 2 小时 | 证明发起操作的员工身份与用户角色 |

接口提供方按以下步骤校验请求：

1. 使用 `getJwks` 返回的公钥校验 token 签名与有效期。
2. 校验服务 token 的 `aud` 包含本子系统。
3. 请求携带员工 token 时，校验员工 token 中的租户 ID 与 `X-Eoto-Tenant-Id` 一致。
4. 按员工 token 中的全部用户角色计算权限。

子系统发布领域事件时，消息中间件按发布方限制写入权限。每个子系统只能向本子系统的事件通道发布事件。

### 6. 文件存储

`eoto Core` 统一存储上传文件，例如导入表格、聊天截图、聊天记录文件、银行回单与申报清单。文件按以下步骤上传：

1. 调用方调用 `createFileUpload`，获得文件 ID 与预签名上传 URL。
2. 调用方向预签名 URL 上传文件内容。
3. 调用方调用 `completeFileUpload`。`eoto Core` 计算 SHA-256 摘要，并将文件设为可用。

只有上传方子系统可以删除文件。经营财务子系统使用 SHA-256 摘要识别重复凭证。

### 7. 审计

每个可写业务对象必须携带 `AuditInfo`。`AuditInfo` 记录创建与最近一次更新的执行者、时间与来源。

### 8. 错误与分页

接口按以下规则返回错误与分页数据：

- **错误**：遵循 RFC 9457，`code` 字段使用 `common.schema.json` 中的错误码。
- **分页**：使用游标分页，请求参数为 `cursor` 与 `limit`。

### 9. 领域事件

领域事件遵守以下规则：

1. 事件信封参照 CloudEvents 1.0，并增加 `tenant_id` 与 `aggregate_version`。
2. 投递语义为至少一次。订阅方必须按事件 `id` 去重。
3. 订阅方必须丢弃 `aggregate_version` 低于已处理版本的事件。
4. 事件只携带最少字段。订阅方需要更多数据时，调用发布方的对外接口读取。

---

## 四、数据归属

> [!CAUTION]
> **严禁在归属方以外写入本节列出的业务对象。** 其他子系统必须通过实体 ID 引用，并通过归属方的对外接口读取。

| 主数据实体或业务对象 | 归属方 | 定义文件 |
| :--- | :--- | :--- |
| 员工、部门 | `eoto Core` | `core.schema.json` |
| 文件 | `eoto Core` | `core.schema.json` |
| 客户企业开通配置、低风险场景、人工确认请求、答复草稿、AI 生成消息记录、存量数据导入任务 | `eoto Core` | `core.schema.json` |
| 客户、特殊事项、合同、销售订单、续费跟进项 | CRM 子系统 | `sales.schema.json` |
| 商品、采购订单、服务计划、服务任务、服务负责人分配记录、纳税申报状态同步记录 | ERP 子系统 | `flow.schema.json` |
| 回款计划、应收、资金流水、资金登记申请、期初欠费批次、欠费状态 | 经营财务子系统 | `cash.schema.json` |
| 消息模板、外发消息、客户消息 | `eoto Link` | `link.schema.json` |

---

## 五、人工确认的交互方式

> [!CAUTION]
> **必须在收到 approved 结果后才能执行需要人工确认的操作。** 业务对象在确认前不得发生任何变更。

需要人工确认的操作按以下步骤执行：

1. 提交请求的子系统调用 `eoto Core` 的 `createConfirmationRequest`，并向调用方返回 202 与人工确认请求 ID。
2. 人工确认中心按操作类型、金额限额与发起人规则分配授权角色。
3. 人工确认中心调用 `eoto Link` 的 `createApprovalTask`，在协同入口平台中创建审批。
4. 授权角色处理审批后，`eoto Link` 调用 `eoto Core` 的 `decideConfirmationRequest`。
5. `eoto Core` 发布 `confirmation.resolved` 事件。
6. 提交请求的子系统收到事件后，执行或取消操作。

---

## 六、客户消息的交互方式

### 1. 发起客户提醒

ERP 子系统与经营财务子系统按以下步骤发起客户提醒：

1. 子系统在提醒时间调用 `eoto Core` 的 `requestCustomerReminder`。
2. `eoto Core` 选择 AI 生成消息或消息模板，并生成消息内容。
3. `eoto Core` 调用 `eoto Link` 的 `sendOutboundMessage`。
4. `eoto Link` 直接发送企业微信消息。个人微信消息进入发送人的待发送清单。
5. 消息发送后，`eoto Link` 发布 `outbound_message.sent` 事件。ERP 子系统据此将票据收集节点设为已提醒。

### 2. 处理客户消息

系统按以下步骤处理客户消息：

1. `eoto Link` 接收企业微信会话存档消息、个人微信消息导入或员工说明，并发布 `customer_message.received` 事件。
2. `eoto Core` 读取消息内容，识别客户、业务数据与风险等级。
3. 消息属于低风险场景时，`eoto Core` 调用相关子系统更新业务数据。
4. 消息包含高风险内容，或系统无法判断风险等级时，`eoto Core` 生成答复草稿，并提交人工确认。

---

## 七、相对契约设计输入的调整

本版本在用户故事契约设计输入的基础上做了以下调整：

| 调整 | 原因 |
| :--- | :--- |
| 新增 `confirmation.resolved` 事件 | 用事件向提交请求的子系统返回人工确认结果 |
| 新增 `customer.recording_stopped` 事件 | `eoto Link` 需要据此删除原始消息并拒绝之后的导入 |
| 新增 `customer_message.received` 与 `outbound_message.sent` 事件 | 连接 `eoto Link` 与其他子系统的客户消息流程 |
| 新增 `requestCustomerReminder` 接口 | 低风险场景的启用状态由 `eoto Core` 持有。子系统不自行判断发送方式 |
| 新增资金登记申请对象 | 确保资金流水只在人工确认后写入 |
| 新增存量数据导入任务对象 | 由 `eoto Core` 编排导入流程，客户与期初欠费分别写入归属方 |
| 采购订单只定义核心字段 | 采购在第二阶段交付。主数据模型要求七个实体都有定义 |
| 特殊事项归 CRM 子系统，改为只能追加的记录列表 | 特殊事项是客户档案的一部分。交接时必须完整保留 |
| 新增认证接口与员工 token | 接口提供方从已验签的 token 中读取员工身份，不信任明文请求头 |
| 新增文件存储接口 | 导入、截图、凭证与申报清单都需要统一的文件存储与摘要 |

---

## 八、发布前待确认事项

架构师批准发布前，团队必须确认以下事项：

1. **默认权限矩阵**：各用户角色可以调用的操作尚未定义。
2. **token 有效期**：服务 token 15 分钟与员工 token 2 小时为默认值，需要架构师确认。
3. **待确认参数**：账龄分段、财务人员限额与原始消息保存期限等参数，见用户故事文档的待确认参数汇总。
