# 数据库账号权限总表

> **最后更新**: 2026-06-30 15:54  
> **维护规则**: 以后每次新开账号/授权，必须在此文档末尾追加记录

---

## 一、数据库服务器信息

| 配置项 | 值 |
|--------|-----|
| Host | `uclaw-db.yjzf.com` |
| 端口 | `3306` |
| MySQL 版本 | `5.7.44-log` |
| 字符集 | `utf8mb4` |

---

## 二、数据库 ↔ 账号映射表（过渡期）

> 来源：2026-06-17 截图（用于过渡期，预计下周将分读写权限下发账号）  
> **注意**：涉及中文的数据库名及表名均以替换成字母型

| 旧数据库名 | 新数据库名 | 权属人 | 用户名 | 密码 |
|-----------|-----------|--------|--------|------|
| 优居数据 | `st_youjudata` | 王冬梅 | `wangdongmei` | `wangdongmei123` |
| 新房数据 | `st_xinfangdata` | 邓蓉 | `dengrong` | `dengrong123` |
| xinfang_data | `xinfang_data` | 邓蓉 | `dengrong` | `dengrong123` |
| yj_data | `yj_data` | 冉启荣 | `ranqirong` | `ranqirong123` |
| youju_buildings | `youju_buildings` | 郝立波 | `haolibo` | `haolibo123` |
| youju_data | `youju_data` | 冉启荣 | `ranqirong` | `ranqirong123` |
| hexiaoying_data | `youju_war_one` | 何晓莹 | `hexiaoying` | `hexiaoying123` |

---

## 三、AI 助手管理的数据库账号

> 以下账号由 OpenClaw AI 助手创建和管理，权限变更需在此记录

### 3.1 youju_operation 数据库

| 用户名 | 密码 | 权限 | 说明 | 创建时间 |
|--------|------|------|------|---------|
| `youju` | `Youju2024@Data` | ALL（全部权限） | 高权限管理账号 | - |
| `liujie` | `liujie2026` | ALL（全部权限） | 业务管理账号 | 2026-06-17 |
| `liuying` | `liuying2026` | SELECT（只读） | 只读查询账号 | 2026-06-17 |
| `shibaiyu` | `shibaiyu123` | SELECT（只读） | 只读查询账号 | 2026-06-17 |

### 3.2 youju_data 数据库

| 用户名 | 密码 | 权限 | 说明 |
|--------|------|------|------|
| `ranqirong` | `ranqirong123` | ALL（全部权限） | 主数据库管理账号 |

### 3.3 youju_war_one 数据库（原 hexiaoying_data，2026-06-30 重命名）

| 用户名 | 密码 | 权限 | 说明 |
|--------|------|------|------|
| `hexiaoying` | `hexiaoying123` | ALL（全部权限） | 管理账号 |
| `chenyuting` | `chenyuting123` | SELECT（只读） | 只读查询账号 |

### 3.4 penghui_data 数据库

| 用户名 | 密码 | 权限 | 说明 |
|--------|------|------|------|
| `penghui` | `penghui123` | ALL（全部权限） | 管理账号 |
| `caijingjing` | `caijingjing123` | SELECT（只读） | 只读查询账号 |
| `laihuanxin` | `laihuanxin123` | SELECT（只读） | 只读查询账号 |

### 3.5 liangyiyuan_data 数据库

| 用户名 | 密码 | 权限 | 说明 |
|--------|------|------|------|
| `liangyiyuan` | - | ALL（全部权限） | 管理账号（权属人） |
| `caopingping` | `caopingping123` | SELECT（只读） | 只读查询账号（曹萍萍） |

### 3.6 其他数据库

| 数据库名 | 用户名 | 密码 | 权限 | 说明 |
|---------|--------|------|------|------|
| `st_youjudata` | `wangdongmei` | `wangdongmei123` | - | 优居数据（王冬梅） |
| `st_xinfangdata` | `dengrong` | `dengrong123` | - | 新房数据（邓蓉） |
| `xinfang_data` | `dengrong` | `dengrong123` | - | 新房数据（邓蓉） |
| `youju_buildings` | `haolibo` | `haolibo123` | - | 楼盘数据（郝立波） |
| `yj_data` | `ranqirong` | `ranqirong123` | - | 业务数据（冉启荣） |
| `youju_war_one` | `hexiaoying` | `hexiaoying123` | - | 一战区数据（何晓莹） |

---

## 四、youju_operation 数据库表清单

> 共 18 个表（2026-06-17 统计）

| 表名 | 说明 |
|------|------|
| `bj_lz_franchise_metrics_202606` | 北京六战区招商指标（2026年6月） |
| `bj_lz_hr_metrics_202606` | 北京六战区人事指标（2026年6月） |
| `bj_lz_secondhand_biz_202606` | 北京六战区二手业务（2026年6月） |
| `yjzf_2026_06_10_151447_数据指标_城市公司` | 数据指标报表 |
| `yjzf_2026_06_10_151458_数据指标_城市公司` | 数据指标报表 |
| `yjzf_investment_contract_20260611_151428` | 招商合同 |
| `yjzf_investment_contract_20260617_033240` | 招商合同 |
| `yjzf_investment_contract_detail_20260615_093239` | 招商合同明细 |
| `yjzf_investment_contract_detail_20260615_093342` | 招商合同明细 |
| `yjzf_investment_contract_summary` | 招商合同汇总 |
| `yjzf_investment_contract_summary_20260611_151759` | 招商合同汇总 |
| `yjzf_liuzhanqu_cduan` | 六战区C端数据 |
| `yjzf_liuzhanqu_polinglv` | 六战区拨铃率 |
| `yjzf_monthly_hr_city_company` | 月度人事-城市公司 |
| `yjzf_monthly_store_city_company` | 月度门店-城市公司 |
| `yjzf_monthly_trade_city_company` | 月度交易-城市公司 |
| `yjzf_monthly_trade_with_comparison` | 月度交易对比 |
| `yjzf_yesterday_trade_city_company` | 昨日交易-城市公司 |

---

## 五、youju_data 数据库表清单

| 表名 | 说明 |
|------|------|
| `ods_city_flow_data` | 城市流量数据 |
| `ods_franchising_agreement_da` | 招商加盟合同主表 |
| `ods_franchising_agreement_da_changelog` | 合同变更日志 |
| `ods_wecom_archive_messages` | 企微归档消息 |
| `sync_log` | 同步日志 |
| `youmai_sign_deal_monthly` | 优卖签约成交月报 |

---

## 六、权限变更记录

> 所有权限变更必须在此记录，按时间倒序排列

| 日期 | 操作 | 用户名 | 数据库 | 权限 | 操作人 | 备注 |
|------|------|--------|--------|------|--------|------|
| 2026-06-29 | 权限升级 | `penghui` | `penghui_data` | ALL（全部权限） | AI | 从SELECT升级为ALL |
| 2026-06-29 | 创建 | `caijingjing` | `penghui_data` | SELECT（只读） | AI | caijingjing123 |
| 2026-06-29 | 创建 | `laihuanxin` | `penghui_data` | SELECT（只读） | AI | laihuanxin123 |
| 2026-06-30 | 数据库重命名 | `hexiaoying_data` → `youju_war_one` | 保留所有账号权限不变 | AI | 一战区数据 |
| 2026-06-30 | 密码重置 | `hexiaoying` | `youju_war_one` | ALL | AI | 新密码 hexiaoying123 |
| 2026-06-30 | 创建 | `caopingping` | `liangyiyuan_data` | SELECT（只读） | AI | caopingping123（曹萍萍） |
| 2026-06-29 | 创建 | `chenyuting` | `youju_war_one` | SELECT（只读） | AI | 原 hexiaoying_data |
| 2026-06-17 | 创建 | `shibaiyu` | `youju_operation` | SELECT（只读） | AI | shibaiyu123 |
| 2026-06-17 | 创建 | `liuying` | `youju_operation` | SELECT（只读） | AI | liuying2026 |
| 2026-06-17 | 创建 | `liujie` | `youju_operation` | ALL（全部权限） | AI | liujie2026 |
| 2026-06-17 | 恢复 | `liujie` | `youju_operation` | ALL | AI | 误删后恢复 |
| 2026-06-17 | 创建 | `youju_area_6` | - | - | AI | youju_operation 副本（后已同步回 youju_operation） |

---

## 七、重名用户说明

> ️ 企业微信通讯录中有两个重名的「王冬梅」，必须严格区分：

| 姓名 | userid | 部门ID | 状态 |
|------|--------|--------|------|
| 王冬梅 | `wangdongmei` | 281 | ✅ **正确的，始终使用这个** |
| 王冬梅 | `19117501754` | 5067 | ❌ 错误的，禁止使用 |

---

## 维护规则

1. **每次新开账号**：在本文件「三、AI 助手管理的数据库账号」和「六、权限变更记录」中追加记录
2. **每次权限变更**：在「六、权限变更记录」中追加记录
3. **每次数据库结构变更**：在对应的表清单中更新
4. **过渡期结束后**：更新正式权限分配表
