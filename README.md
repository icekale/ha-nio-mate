# NIO Mate for Home Assistant

把 [NIO Mate](https://github.com/icekale/nio-mate) 里的蔚来、乐道和萤火虫车况接入 Home Assistant，并带一张车辆卡片。[English](README.en.md)

![浅色和深色的车辆卡片，以及点开后的概览](docs/cards.webp)

它只读你自己的 NIO Mate，不连蔚来，不需要蔚来账号，也不能控制车辆。

## 需要什么

- NIO Mate 的 Docker 版，v2.15.0 或更新。Mac 版见[用 MQTT 接入](#用-mqtt-接入)。
- Home Assistant 2025.12 或更新。

## 安装

**Home Assistant 2026.11 或更新**：打开「设置 → Marketplace」，点右上角的「从链接添加」，填 `https://github.com/icekale/ha-nio-mate`，安装后重启 Home Assistant。第一次用会要求登录 GitHub。

**更早的版本，已经装了 [HACS](https://hacs.xyz)**：打开 HACS，在右上角菜单选「自定义存储库」，填上面的地址，类型选「集成」，下载后重启。

**手动**：把 `custom_components/nio_mate` 复制到 Home Assistant 配置目录的 `custom_components` 里，重启。

## 连接

1. 在 NIO Mate 打开「设置 → 同步与设置 → Home Assistant」，生成密钥。密钥只显示这一次。
2. 在 Home Assistant 打开「设置 → 设备与服务 → 添加集成」，选 NIO Mate，再选「连接 NIO Mate（Docker 版）」。
3. 填上地址和密钥。地址就是平时打开 NIO Mate 网页的地址，例如 `192.168.1.10:17861`；两个程序在不同设备上时，不要填 `localhost`。

账号里的每辆车都会成为一个设备，以后新增的车也会自动出现。

## 卡片

编辑仪表盘，点「添加卡片」，搜索 `NIO Mate`。整行放一辆，或一行并排放两三辆都可以。

卡片平时显示电量、续航和状态，有需要留意的事就说那件事：没锁车、哪扇门窗没关、胎压偏低、几点充满、读数已经旧了。点开是概览，再点任意一行可以看它的历史。

在编辑里可以选车、改名称、选显示 CLTC 还是实估续航，也可以换背景颜色或图片。用 YAML 写：

```yaml
type: custom:nio-mate-card
device_id: 设备页地址最后的那一段
range: actual        # 可选，cltc（默认）或 actual
name: 我的 ES9       # 可选
background: teal     # 可选，颜色名或 #1e3a5c
```

## 有哪些实体

| 类别 | 内容 |
|---|---|
| 电量与续航 | 电量、CLTC 续航、实估续航、续航达成率、总里程 |
| 充电 | 是否在充电、功率、电压、电流、充满还需多久、预计充满时间、充电上限、最近一次充入电量 |
| 状态 | 行驶、充电、驻车或换电，从什么时候开始；地理围栏；地图上的位置 |
| 车锁与门窗 | 车门锁、每扇车门、前舱盖、尾门、充电口、每扇车窗、天窗 |
| 轮胎 | 四个轮胎的胎压和温度 |
| 其他 | 车内外温度、空调、守卫、露营、宠物和离车不下电模式、电池预热和保温、软件版本和升级进度、低压电瓶、车图 |

车没有上报的读数显示为未知，不会当作关着或 0。

Home Assistant 每 30 秒来取一次最近的结果，不会多请求蔚来。车况由 NIO Mate 按自己的间隔读取，默认行驶中每 1 分钟、其他时间每 5 分钟一次；在 NIO Mate 里关闭「记录行程」后会慢一些。

## 自动化例子

晚上车在家、电量低又没充电时提醒。实体名称换成你自己的：

```yaml
alias: 该充电了
triggers:
  - trigger: time
    at: "21:30:00"
conditions:
  - condition: state
    entity_id: device_tracker.wo_de_es9_location
    state: home
  - condition: numeric_state
    entity_id: sensor.wo_de_es9_battery
    below: 30
  - condition: state
    entity_id: binary_sensor.wo_de_es9_charging
    state: "off"
actions:
  - action: persistent_notification.create
    data:
      message: "ES9 只剩 {{ states('sensor.wo_de_es9_battery') }}%，还没充电。"
```

## 用 MQTT 接入

NIO Mate 的 Mac 版只回答本机，要先通过 MQTT 接入：在 NIO Mate 的「设置 → 同步与设置 → Home Assistant」里的 MQTT 部分填好服务器（v2.16.0 及以前是单独的「MQTT」一页），Home Assistant 连接同一台服务器后会自动出现车辆。

想用这张卡片，就再添加 NIO Mate 集成，选「只用卡片，车辆已经通过 MQTT 接入」。

直接连接和 MQTT 只用一种，否则每辆车会出现两次。

## 遇到问题

- **连不上这个地址**：在运行 Home Assistant 的那台设备上，要能打开 NIO Mate 的网页。
- **需要新的密钥**：NIO Mate 里换过密钥，或关闭过 Home Assistant。重新生成一个，在集成页点「重新配置」填进去。
- **蔚来登录已失效**：打开 NIO Mate 重新登录，提醒会自动消失。
- **找不到卡片**：先刷新页面。仪表盘资源如果是用 YAML 管理的，也要重启一次 Home Assistant。
- **换了车或车名**：车名会自动更新。已经离开账号的车不会自动删除，可以在它的设备页手动删除。

反馈问题时，可以附上集成页的「下载诊断信息」，里面的地址、密钥、车名和位置已经去掉。

## 隐私

只连接你填写的那台 NIO Mate，没有其他网络请求。不想让 Home Assistant 知道车在哪里，在 NIO Mate 的同一页关掉「也给车辆位置」。

## 开发

```sh
pip install -r requirements_test.txt
pytest
node --test "tests/*.test.mjs"
```

测试用的车况是编的，和 NIO Mate 的接口样例是同一份。

## 许可

[AGPL-3.0-or-later](LICENSE)。本项目为个人学习与交流用途，与蔚来（NIO）官方和 Home Assistant 项目无关。
