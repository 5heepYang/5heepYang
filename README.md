<p align="center">
  <img src="assets/profile-banner.webp" alt="5heepYang，小羊与青蓝色照片卡片" width="100%">
</p>
<p align="center">我是 Sheep。我关注 Go 后端和文件存储，目前在做软工集市图床。</p>

## 主力项目 · 软工集市图床

为软工集市提供图片与文档的上传、存储和直链服务，配有 Vue 3 管理界面。

`Go` · `Gin` · `Vue 3` · `SQLite` · `MinIO` · `tus`

| 功能 | 能做什么 |
| --- | --- |
| **断点续传** | 网络中断后可从已有进度继续上传，单文件最高 150 MB。 |
| **图片处理** | 自动生成缩略图，直链支持按需缩放。 |
| **存储与管理** | 支持 MinIO 和本地磁盘存储，可在管理界面搜索文件、切换可见性。 |

[查看图床源码 →](https://github.com/5heepYang/SSE_Market_ImageFilebed) · [上传 API 文档 ↗](https://github.com/5heepYang/SSE_Market_ImageFilebed/blob/main/docs/api-upload.md)

## 🐑 图床实验台

<details>
<summary><strong>上传到 64 MB 时断网了，接下来会发生什么？</strong></summary>

只要上传会话还在，客户端就能用 `HEAD` 查询服务端已保存的 `Upload-Offset`，再从那个字节用 `PATCH` 接着传。

```mermaid
flowchart LR
    upload["上传分片"] --> done["上传完成"]
    upload -->|网络中断| resume["查询已保存的偏移量"]
    resume -->|恢复连接| upload
```

</details>

<details>
<summary><strong>同一张图，怎样同时服务列表和详情页？</strong></summary>

| 用途 | 在原图直链后加上 |
| --- | --- |
| 列表缩略图 | `?w=320` |
| 详情页大图 | `?w=1280` |

图床按比例缩放，不放大小图。同一组参数再次请求时，可以复用已缓存的结果。

</details>

有使用问题或点子，欢迎[提一个 Issue](https://github.com/5heepYang/SSE_Market_ImageFilebed/issues)。

## 其他项目

**[逸森友会 · Yat-forest](https://github.com/5heepYang/Yat-forest)** · 把校园树木认养、低碳打卡和 AI 凭证核验连起来的微信小程序。
