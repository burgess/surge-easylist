# Surge 去广告

在 Surge 模块中从 URL 安装并启用，使用规则模式。之前使用增强版的用户请移除旧订阅，原地址用户刷新模块即可。

```
https://raw.githubusercontent.com/burgess/surge-easylist/main/EasyList.sgmodule
```

取自 VidKap 1.0.16 索引的 18 个公开上游，每天北京时间 04:23 计划运行，Surge 每 24 小时检查资源。所有地区列表一起处理，和 App 按地区或语言选择的效果可能不同。Actions 可手动启动。构建失败时不提交。

- domains.txt 包含无附加条件的整域规则，影响所有经过 Surge 的应用。
- paths.list 包含固定主机及字面路径前缀，匹配 HTTP 引擎可见的 URL。HTTPS 需要用户单独配置对应主机的 MITM，模块不启用解密。不要为了去广告解密所有网站。
- 不转换复杂 CSS、弹窗脚本、资源类型、第三方限制、通配路径等。只保留可识别的整域放行，忽略局部例外，可能误拦正常播放和跳转。遇到异常先停用模块对比。可在 allow.txt 每行添加一个公开域名并重新构建，请勿提交私密信息。
- 本地执行 python3 -m unittest 和 python3 build.py，需要 curl。使用 [Public Suffix List](https://publicsuffix.org/) 检查共享后缀。

## 通用 CSS 和 HTTPS

更新模块并开启脚本。EasyListCSS 会对 Surge HTTP 引擎可读的网页尝试注入通用 CSS，再合并主机及其父域的专用规则和例外。无需填写网站，也不要求站点同时具备 CSS 和路径规则。额外的通用选择器覆盖广告插槽、浮层和应用推广标记。

- HTTPS 仍需开启 MITM 并信任本机证书。模块参数 extra_mitm 默认 off.invalid，仅使用现有解密设置及自动主机列表。要让名单外的网页也参与解密，可将参数设为星号 `*` 并保存。无需修改主配置。恢复 off.invalid 后停止本模块的额外通配，主配置和其他模块的规则仍然有效。
- **风险** 设置星号会扩大到其他 App，可能解密登录、支付、私信、表单和 Cookie，证书绑定可能导致连接失败。已在通配前排除部分敏感主机，不能覆盖全部，其他更早匹配的规则也可能改变结果。脚本可以读取明文，当前代码不上传或记录网页内容。仅在理解并接受风险后开启。
- 本模块保留自动主机列表，取有站点 CSS 和路径规则的交集。其余站点的 CSS 只要网页已被解密即可应用。默认排除部分敏感主机。请勿在公开仓库提交私有网址。
- 仅处理有 head 的 UTF-8 HTML，限制 2 MiB，跳过常见静态资源。每页约增加 400 KB 样式。严格 CSP、其他先匹配的响应脚本、独立 iframe、Shadow DOM 或网页自己的样式可能影响效果。全局响应脚本也可能抢先匹配其他模块的请求。CSS 只控制显示。运行 node test_css.js 测试。

## 来源及许可

[sources.json](sources.json) 列出各列表作者项目、订阅与许可链接。输出按来源分段，每段由对应列表筛选、转换、去重和合并，采用各自的许可。The EasyList authors (https://easylist.to/)、The ABPindo authors、Liste FR 和 Liste AR 使用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。RU AdList 为 CC BY 3.0，YousList 为 CC BY 4.0，AdGuard 和 ABPVN 按 GPLv3，EasyList Thailand 按 Apache 2.0。转换源码 build.py、cosmetic.py 和 inject.js 按 GPLv3 提供。

## 播放器广告过滤

V5 在同一响应脚本中处理 HTML 播放器容器的 data-config JSON。要求有正片地址，跳过直播和无法解析的配置。清空 pre_ads、post_ads 和 pause_ads 数组，移除 ssp_ads 中已知的横竖屏前后贴和暂停广告位。保留正片线路及未知字段。不修改视频文件或播放列表。独立接口下发的广告、动态生成的配置及合入正片的广告不在处理范围。需开启脚本，HTTPS 还需解密页面主机。

另有原生 Body Rewrite 备用规则，需打开重写。仅对特定格式的非直播 DPlayer 属性 JSON 重命名四个广告字段，让播放器忽略它们，不改视频地址。其他格式由脚本处理。更新后请在新标签页直接打开详情页，已初始化的播放器不会自动重载。
