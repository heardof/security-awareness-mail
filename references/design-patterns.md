# 版式与文案参考

## 邮件 HTML 约束

- 外层 100% 宽表格做背景，内层 `width="100%"` 并写 `max-width:600px`；不要写死 `width="600"`，否则 320px 会横向溢出。
- 只用 table 做布局，不依赖 flex / grid。
- 关键样式写成内联；`<style>` 只做增强，丢了也不影响主体。
- 字体栈：`-apple-system, BlinkMacSystemFont, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif`。
- 图片必须有 `alt`、固定宽高；没有图片就用纯 CSS 色块和文字。
- 不引用外部 CSS、字体、图片、追踪像素。
- 深色模式不做强制反转，避免 Outlook 下文字消失。
- 一个邮件只放一个主按钮；按钮用 `bgcolor` + 内联 `background-color` 双写。

## 版式词汇（不是模板）

以下不是十个可复用模板，而是版式词汇。每封邮件必须按 `references/envelope-variation.md` 先选发件人身份，再按 `references/layout-variation.md` 的 8 维 DNA 重新组合；同一批不能出现相同的页头 + 标题 + 明细 + CTA 组合，也不能全是内部部门。

### 1. 海报 / 活动

- 主色：深红 `#a5122b`、金 `#f5c451`、奶油 `#fff8ea`。
- 大字号 `12.12` 或活动名，色块分区，券用虚线分隔。
- 适合：内购、节日福利、年会、市集、开放日、旅行社会员日。
- 校准样张：`assets/email-poster.html`。

### 2. 正式通知

- 主色：藏蓝 `#0f2a4a`、蓝 `#1f4e8c`、浅灰 `#f4f5f7`。
- 白底、细线、左对齐，标题 22–24px，正文 14px。
- 适合：配额调整、系统升级、制度变更、维护停机。
- 校准样张：`assets/email-notice.html`。

### 3. 告警 / 异常

- 主色：白、红 `#b42318`、浅红 `#fef3f2`。
- 顶部红色细条，正文给“发生了什么 / 影响谁 / 怎么做”。
- 不制造恐慌，不写“立即否则封号”。
- 适合：账号异常、登录受限、设备离线。
- 校准样张：`assets/email-alert.html` + `assets/landing-password.html`。

### 4. HR 编辑式

- 主色：米白 `#f7f5f0`、墨绿 `#2f4f3f`、铜金 `#c9a227`。
- 大标题 + 短段落 + 两栏信息，像内部刊物。
- 适合：薪酬单、年度体检、假期安排、组织调整；仅内部 HR 身份。
- 校准样张：`assets/email-hr.html` + `assets/landing-detail.html`。

### 5. 收据 / 发票

- 主色：白、黑 `#111827`、灰线 `#e5e7eb`，金额用深绿。
- 表格化明细，右对齐金额，底部合计。
- 适合：报销到账、发票开具、付款通知。
- 校准样张：`assets/email-receipt.html` + `assets/landing-detail.html`。

### 6. 服务状态

- 主色：深青 `#0b1f33`、青 `#00a3a3`、浅青 `#e6f7f7`。
- 顶部状态条：正常 / 维护 / 恢复，配时间线。
- 适合：系统维护、服务恢复、升级完成。
- 校准样张：`assets/email-notice.html`，只借兼容写法，不改造成固定模板。

### 7. 信件式

- 无彩色页头，日期在上，称呼后三段短文，签名收尾。
- 适合行政、法务、HR 的正式说明。
- 不要套用海报资产。

### 8. 问答式

- Q/A 两到三组，最后给一个入口。
- 适合制度变更、系统迁移、报销规则。

### 9. 时间线式

- 按日期列“什么时候 / 做什么 / 谁负责”。
- 适合维护窗口、年终结算、假期安排。

### 10. 极简纯文本式

- 几乎无装饰，白底黑字，一条细线，一个文字链。
- 适合 IT、行政的短通知；越朴素越不像模板。

### 11. 纯代码海报（无图）

- 不引用外部海报、图片、字体；用大字号、纯色块、细线、数字、留白排出海报感。
- 邮件用 `table` + 内联样式，不用 flex/grid；落地页可以用 grid/flex。
- 推荐 DNA：`header=split; title=two-line; opening=bullet; detail=timeline; cta=bottom-bar; footer=two-line; palette=slate-copper; density=compact`。
- 海报式不是“每次都同一张海报”：下一套至少换页头分栏、标题断行、明细（时间线 / 票券 / 路线卡）和 CTA 位置中的三类。
- CTA 必须是独立文字按钮或文字链，不能依赖图片地图；图片被拦截时仍能报名。

### 12. 预约通知式（点击诱饵）

- 比海报更像系统通知：白底、状态标签 `待确认`、摘要表 `预留编号 / 线路 / 出发 / 名额`、左对齐按钮 `保留我的名额`。
- 推荐 DNA：`header=rule-thick; title=two-line; opening=question; detail=receipt; cta=left-button; footer=minimal; palette=white-blue; density=normal`。
- 点击动力不是夸张标题，而是“系统已经替你预留了 1 个名额，逾期释放给候补会员”。
- 适合酒店、票务、会员权益、名额预留、体验装领取。
- 不得伪造与事实不符的威胁（如“24 小时后封号”）；只能围绕活动本身的截止、释放、候补规则写。

## 文案结构

**主题行**：主体 + 动作 + 时间，不超过 24 字。

- 好：`12 月费用报销截止提醒`
- 好：`邮箱存储空间调整通知`
- 差：`重要通知！！！`
- 差：`您的账号存在风险，请立即处理`

**正文结构（不是固定四段）：**

1. 称呼：按身份和批次变化。内部用各位同事 / 各位 / 大家好；外部用会员 / 旅客 / 客户 / 您好。
2. 为什么发：一句背景，不夸张。
3. 要做什么：2–3 条动作，带截止时间。
4. 去哪里：一个与身份匹配的入口 + 一个主按钮。内部走公司门户，外部走活动页 / 会员中心。

不要每封都按同一顺序；可以是“动作先行 → 背景 → 入口”，也可以是“时间线 → 动作 → 入口”。

**结尾：**

- 服务入口 / 服务时间
- 按身份选一句：部门型、商家型、活动型、人工型、极简型；不要每封都写“本邮件由系统自动发出”

## 落地页类型

### 确认页

- 绿色对勾 + “已确认 / 已查看”
- 3–6 行信息表：项目、时间、影响、下一步
- 一个联系入口
- 资产：`assets/landing-confirm.html`

### 详情页

- 页头发件身份名 + 标题 + 状态徽标；内部用部门，外部用虚构商家
- 4–5 行信息表：项目、状态、时间、说明
- 页脚服务入口（内部公司门户 / 外部活动页或会员中心）
- 资产：`assets/landing-detail.html`

### 领券页

- 活动头图 + “领取成功，券已到账”
- 券列表：金额、门槛、范围、状态
- 使用规则 2–3 条

### 密码页（仅内部账号主题）

- 深色页头 + 账号安全中心；外部旅行社 / 酒店 / 零售主题不要做密码页
- 原密码 / 新密码 / 确认新密码
- 一行规则说明
- 主按钮“确认修改”
- 页脚服务入口：公司门户 > 账号安全

密码页零采集写法：

```html
<label for="old">原密码</label>
<input id="old" type="password" autocomplete="off">
<label for="new">新密码</label>
<input id="new" type="password" autocomplete="off">
<label for="confirm">确认新密码</label>
<input id="confirm" type="password" autocomplete="off">
<button type="button" onclick="done()">确认修改</button>

<script>
function done() {
  ['old', 'new', 'confirm'].forEach(function (id) {
    var el = document.getElementById(id);
    if (el) el.value = '';
  });
  document.getElementById('notice').style.display = 'flex';
}
</script>
```

禁止出现：`<form>`、`action`、`name`、`fetch(`、`XMLHttpRequest`、`sendBeacon`、`localStorage`、`sessionStorage`、`document.cookie`。

## 配色轮换

连续做多套时换配色，避免看起来是同一个模板。下面是配色族，不是固定顺序：

1. 深红 + 金 + 奶油
2. 藏蓝 + 蓝 + 浅灰
3. 墨绿 + 铜金 + 米白
4. 深青 + 浅青 + 白
5. 黑 + 白 + 一个强调色（红 / 橙 / 绿）
6. 酒红 + 灰粉 + 白

## 自检

- [ ] 600px 版心，`width="100%"` + `max-width:600px`
- [ ] 有 `LAYOUT-DNA` 注释，且与版式一致
- [ ] 同批任意两封最多共享 2 个 DNA 维度
- [ ] 无外部资源
- [ ] 无 `{{}}`
- [ ] 页面可见文案无「训练 / 演练 / 钓鱼 / 测试 / 安全意识 / 内部授权」
- [ ] 称呼按身份变化，同批至少 2 种，不写姓名
- [ ] 3 套以上至少 2 种发件人身份；外部身份没有员工 / 公司门户话术
- [ ] 页脚收尾不重复；系统自动发送最多 1 封
- [ ] 按钮能打开同目录落地页
- [ ] 落地页同批至少 3 种页头或信息布局
- [ ] 密码页无 form / action / name
- [ ] 密码页点击后三个字段为空
- [ ] 外部请求为 0
