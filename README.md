# Surge · EasyList + EasyList China

在 Surge 的「模块」中选择从 URL 安装，粘贴下方地址并启用。在规则模式下使用，无需 MITM。

```
https://raw.githubusercontent.com/burgess/surge-easylist/main/EasyList.sgmodule
```

GitHub Actions 每天北京时间 04:23 计划运行，实际启动可能延迟。仅在域名变化时提交。Surge 每 86400 秒检查远程域名集。也可以在 Actions → Update EasyList 手动运行。首次使用请确认 Surge 能下载 raw.githubusercontent.com 的资源。

只转换无附加条件的整域规则，包含子域。跳过路径、第三方、资源类型及页面元素隐藏规则。排除可识别的显式例外主机和相关父子域，无法完整还原浏览器白名单。规则影响所有经 Surge 处理的应用和主页面访问，可能误拦。遇到异常先关闭模块排查。仓库所有者可在 allow.txt 每行写一个需排除的域名并手动运行更新。公开仓库中请勿填写私有域名。

本地使用 Python 3 和 curl，执行 `python3 -m unittest && python3 build.py`。检查上游标题、条目数量、公共后缀及常用站点，条目数变化超过 20% 时停止发布。失败时保留上一版。

## 数据来源和许可

domains.txt 由 The EasyList authors (https://easylist.to/) 的 [EasyList](https://easylist.to/easylist/easylist.txt) 和 [EasyList China](https://easylist-downloads.adblockplus.org/easylistchina.txt) 筛选、去重并转换为 Surge DOMAIN-SET，按 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) 共享，见[上游许可](https://easylist.to/pages/licence.html)。构建时使用 [Public Suffix List](https://publicsuffix.org/) 校验。

## 增强版（与标准版二选一）

https://raw.githubusercontent.com/burgess/surge-easylist/main/EasyList-Enhanced.sgmodule

enhanced.txt 同样仅转换无条件整域拦截，保留可识别的 @@||域名^ 整域放行及 allow.txt，但忽略路径、站点和资源类型限定的放行例外，可能影响登录、播放、跳转等功能。遇到误拦请停用增强版，切回标准版。两个版本均不隐藏网页元素。
