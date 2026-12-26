<div align="center">

<img src="logo_round.png" width="140" height="140" alt="ZetraGram Logo"/>

# ZetraGram

**Индивидуальный Android-клиент Telegram с глубокой визуальной кастомизацией, системой бейджей, баннерами профиля, режимом призрака и поддержкой плагинов.**

[![Telegram](https://shields.io/badge/Telegram-%40ZetraGram-26A5E4?style=flat&logo=telegram&logoColor=white)](https://t.me/ZetraGram)
[![Source Code](https://shields.io/badge/GitHub-Source_Code-181717?style=flat&logo=github&logoColor=white)](https://github.com/rowwwex/ZetraGram)
[![Releases](https://shields.io/badge/Releases-Download_APK-3E8E57?style=flat&logo=github&logoColor=white)](https://github.com/rowwwex/ZetraGram/releases)

</div>

---

## Что это

**ZetraGram** — кастомный форк **[exteraless](https://github.com/exteraless/exteraless)**, созданный для тех, кому не хватает стандартных настроек оформления и приватности. Клиент сохраняет полную совместимость с плагинами и модулями на Python, добавляя собственный движок шрифтов, кастомные иконки, оформление профиля, систему значков и центр новостей разработчика прямо внутри приложения. Основа — Telegram для Android **13.3.1**.

* **Имя пакета:** `com.zetragram.messenger` (устанавливается параллельно с официальным Telegram)
* **Поддерживаемая архитектура:** `arm64-v8a` (современные 64-битные устройства Android 8.0+)
* **Подпись сборок:** постоянный ключ подписи — все обновления устанавливаются поверх без потери чатов и настроек

---

## Что внутри

### Эксклюзивы ZetraGram

* **Продвинутый движок шрифтов:** 7 тщательно подобранных встроенных шрифтов (Euclid Circular, Geoform Heavy, Inter, тонкий, с засечками, моноширинный и рукописный) с мгновенным живым предпросмотром каждой карточки, а также возможность импортировать любой собственный шрифт формата `.ttf`, `.otf` или `.zip` из памяти телефона.
* **Коллекция эксклюзивных иконок:** 11 адаптивных иконок лаунчера в стиле Material You (ZetraGram, Neon Rose, Nothing, Deep Cobalt, Cyber Violet, Sunset, Plasma, Emerald, Azure, Mint Pulse, Light) с переключением в один тап.
* **«Ждут ответа» (OwedReply):** цветовой индикатор диалогов, где ожидается ответ; функцию можно отключить внизу настроек.
* **Архитектура и сведения:** ссылки на исходный код ZetraGram, базовую платформу exteraless и благодарности авторам использованных решений.
* **Обновления:** каналы релизов и бета-версий с отдельным экраном истории изменений.

### Возможности плагинов и приватности

* **Система плагинов exteraGram:** поддержка одиночных файлов `.plugin`, архивов `.elyx` / `.eaf`, DEX-плагинов и Java-хуков (Xposed API), а также встроенный рантайм **Python 3.11 (Chaquopy)**.
* **Модель разрешений и защита от сбоев:** прозрачный контроль доступа плагинов к сети, файлам и сообщениям, журнал активности и автоматическое отключение сбойных плагинов при вылетах.
* **Расширенная приватность:** режим призрака (скрытие статуса онлайн, чтения сообщений и набора текста), локальное сохранение удалённых сообщений и полная история редактирования.
* **Гибкий интерфейс:** настройка нижней панели вкладок и бокового меню, динамические темы Monet (включая стиль Inugram) и быстрый вход на другие устройства по QR-коду. Штатное воспроизведение Telegram сохранено.

---

## Установка и сборка

### Установка готового APK
1. Перейдите на страницу [Releases](https://github.com/rowwwex/ZetraGram/releases) и скачайте свежий файл `ZetraGram-arm64-v8a.apk`.
2. Откройте скачанный файл и подтвердите установку (при обновлении старую версию удалять не нужно).

### Сборка через GitHub Actions
1. Создайте форк репозитория и добавьте в `Settings → Secrets and variables → Actions` свои ключи Telegram API (`APP_ID` и `APP_HASH`, полученные на [my.telegram.org](https://my.telegram.org)).
3. Запустите workflow **Release Build** во вкладке **Actions** — готовый подписанный APK появится в артефактах сборки и в разделе релизов.

---

## Благодарности

* **[exteraless](https://github.com/exteraless/exteraless)** - основа клиента ZetraGram.

### Отдельная благодарность

* **[Th3Nekit](https://github.com/Th3Nekit)** / **[Finegram](https://github.com/Th3Nekit/Finegram)** - функция **«Ждут ответа»** (OwedReply): логика и отрисовка кольца портированы из `FGOwedReplyTracker` с разрешения автора.
  * Telegram: [@th3nek1t_projects](https://t.me/th3nek1t_projects)
  * GitHub: [Th3Nekit/Finegram](https://github.com/Th3Nekit/Finegram)

* [Telegram for Android](https://github.com/DrKLO/Telegram)
* Сообщество кастомных клиентов Telegram


---

# English

## What this is

**ZetraGram** is a deeply customized Android fork of **[exteraless](https://github.com/exteraless/exteraless)**, built on Telegram **13.3.1**. It combines full plugin and Python scripting support with a custom font engine, adaptive Material You icons, profile banners, a badge system, and enhanced privacy features.

* **Package name:** `com.zetragram.messenger` (installs alongside the official Telegram client)
* **Architecture:** `arm64-v8a` (64-bit Android 8.0+ devices)
* **Build signing:** persistent signing key — updates install cleanly on top without data loss

## What's inside

### ZetraGram Exclusives

* **Custom Font Engine:** 7 built-in presets (Euclid Circular, Geoform Heavy, Inter, Thin, Serif, Monospace, and Script) with instant live card previews, plus full support for importing custom `.ttf`, `.otf`, or `.zip` font files from device storage.
* **Exclusive Launcher Icons:** 11 adaptive Material You app icons (ZetraGram, Neon Rose, Nothing, Deep Cobalt, Cyber Violet, Sunset, Plasma, Emerald, Azure, Mint Pulse, Light) switchable in one tap.
* **OwedReply:** a colored indicator for personal chats where a reply is expected; it can be disabled at the bottom of settings.
* **Architecture & Info:** links to ZetraGram source, the exteraless base platform, and credits for upstream contributors.
* **Updates:** release and beta update channels with a dedicated changelog screen.

### Plugins & Privacy

* **exteraGram Plugin Ecosystem:** supports standalone `.plugin` files, `.elyx` / `.eaf` archives, DEX plugins, Java method hooks (Xposed API), and an embedded **Python 3.11 (Chaquopy)** runtime.
* **Permission Model & Crash Protection:** fine-grained plugin permissions for network, files, and messages, full activity logging, and automatic safe-mode isolation for unstable plugins.
* **Enhanced Privacy:** ghost mode (hide online status, read receipts, and typing indicators), local preservation of deleted messages, and complete edit history.
* **Flexible UI:** customizable bottom navigation tabs and side drawer, Monet dynamic theming (including Inugram style), and QR login. Standard Telegram media playback is preserved.

## Building via GitHub Actions

1. Fork this repository and add your Telegram API credentials (`APP_ID` and `APP_HASH` from [my.telegram.org](https://my.telegram.org)) to **Repository Secrets**.
2. Run the **Release Build** workflow in the **Actions** tab to compile the signed `arm64-v8a` APK.
