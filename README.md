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

## 自动匹配 HTTPS 和 CSS

更新模块并开启 Surge 脚本。HTTPS 还需要自行启用 MITM 并信任本机证书。无需再填写 css_hosts。若已开启 MITM，更新并启用此模块会直接扩大解密范围。请在安装或更新前查看 EasyList.sgmodule 的 [MITM] 部分。

- 用 %APPEND% 追加同时有站点专用 CSS 隐藏规则和 URL 路径规则的精确主机。无全站通配，不推断 www 或其他子域。所有脚本按相同名单分组。已有的 MITM 设置、其他模块和手动添加的域名不会被移除。
- 根据关键词、mitm-exclude.txt 和 allow.txt 排除可识别的敏感主机。筛选可能漏掉敏感网站，也可能漏拦广告。名单随上游每日变化，模块更新后新名单生效。单次新增超出上版 5%（至少 50 个）时暂停发布。
- MITM 可解密匹配主机的全部 HTTPS 请求，包括登录、表单和 Cookie，范围不限于广告。证书绑定可能导致连接失败。可在主配置的 MITM 列表开头用减号排除主机，或停用模块。不要在公开仓库提交私有网址。
- 脚本可读取匹配网站的明文，当前实现不记录或上传网页内容。仅向符合条件的 UTF-8 HTML 注入 CSS。响应上限 2 MiB，通用 CSS 约 400 KB。网页 CSP、其他优先匹配的响应脚本可能阻止注入。CSS 不阻止资源下载。测试命令为 node test_css.js。

## 来源及许可

[sources.json](sources.json) 列出各列表作者项目、订阅与许可链接。输出按来源分段，每段由对应列表筛选、转换、去重和合并，采用各自的许可。The EasyList authors (https://easylist.to/)、The ABPindo authors、Liste FR 和 Liste AR 使用 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)。RU AdList 为 CC BY 3.0，YousList 为 CC BY 4.0，AdGuard 和 ABPVN 按 GPLv3，EasyList Thailand 按 Apache 2.0。转换源码 build.py、cosmetic.py 和 inject.js 按 GPLv3 提供。
