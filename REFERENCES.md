# 查找实景的起点

自由检索，以下仅供参考。实地要看清哪些角度、还缺什么资料，由制作团队自己判断。已有 refs/ 内容只供选择，网页能打开也要实际看图、播放视频后再采信。

- **瀑布与步道**　[挪威景观公路](https://www.nasjonaleturistveger.no/en/routes/hardangervidda/voringsfossen/) · [景区地图](https://hardangerfjord.fra1.digitaloceanspaces.com/Voringsfossen-area-map-download.pdf) · [主观景台与反向](https://www.photohound.co/spot/voringsfossen-1001674) · [双瀑照片](https://commons.wikimedia.org/wiki/Category:V%C3%B8ringsfossen_and_Tysvikjofossen) · [桥](https://commons.wikimedia.org/wiki/Category:V%C3%B8ringsfossen_bridges)。可搜 Fossli、Fossatromma、Måbødalen、Tysvikjofossen。
- **河谷与房子**　[步行实录](https://www.lifeinnorway.net/flam-church/) · [当地路线与地图](https://www.norwaysbest.com/en/flam/things-to-do/hike-or-bike-the-flam-valley) · [河谷](https://commons.wikimedia.org/wiki/Category:Fl%C3%A5msdalen) · [山间瀑布](https://commons.wikimedia.org/wiki/Category:Brekkefossen,_Fl%C3%A5m) · [车站与铁路](https://en.flamsbana.no/stasjonar)。可搜 Lunden、Brekkesida、Flåmselvi、Nedre Brekke bru、Flåm kyrkje。按照片核实这些地点的相对位置。
- **连续视角**　[弗洛姆至米达尔](https://www.bilibili.com/video/BV1kT411T7QZ/) · [峡湾旅行](https://www.bilibili.com/video/BV17W411L7yt/) · [景观公路阶梯桥](https://www.youtube.com/watch?v=AClhE27E-bI) · [NRK 铁路全程](https://www.youtube.com/watch?v=TFqYZJWVTto)。
- **制图与素材**　[Google Maps](https://www.google.com/maps/place/Fl%C3%A5m/) · [挪威高程](https://hoydedata.no/) · [Copernicus DEM](https://registry.opendata.aws/copernicus-dem/) · [OpenStreetMap](https://www.openstreetmap.org/) · [Poly Haven](https://polyhaven.com/)。30 米地表模型只适于大轮廓，近景用更细资料修正。确认许可后再选用资产。
- **制作方法**　[清华第二版](https://github.com/Westlife-Engineering/Tsinghua-Impressions/tree/main/v2) · [试片](https://github.com/Westlife-Engineering/Tsinghua-Impressions/blob/main/v2/research/production.md) · [审片和返工](https://github.com/Westlife-Engineering/Tsinghua-Impressions/blob/main/v2/research/review.md)。只借鉴方法。

## 网络实测

本次匿名测试中，景观公路、Life in Norway、Norway’s Best、Commons 图库、Copernicus 和 Poly Haven API 可用，两条 B 站视频能播放。Google Maps 能开地点页。Google 网页与图片搜索触发验证，YouTube 要登录，Commons 视频限流，挪威高程及部分 OSM 接口超时。可用 CLI 网页搜索发现原站，受阻时直接换源。无需登录个人账号。

项目环境下可用 `ref-web auto 'https://…' refs/name` 取公开资料，直连不通可选 azure。用 `ref-watch 'https://…'` 测试匿名浏览器播放，设置 `SHOT=work/page.png` 可查看页面，`route 'https://…'` 使用备用浏览器网络。页面标题、媒体状态和时间变化须分别确认。
