# Bazaltix · Каталог приложений / Application catalog

[Foundation](README.md) · [Дорожная карта / Roadmap](ROADMAP.md) · [Интеграции / Integrations](docs/integrations.md)

Каждое приложение можно развивать и выпускать независимо. Foundation содержит общие компоненты для разработчиков. Hub работает как дополнительный инструмент администрирования. Для самостоятельной установки продуктов он не требуется.

Each application has its own release cycle. Foundation supplies shared design assets and integration contracts. Hub is optional.

| Знак | Проект / Project | Назначение / Purpose | Статус / Status |
| --- | --- | --- | --- |
| — | [Foundation](https://github.com/pvtarget-glitch/Bazaltix-Foundation) | Компоненты и контракты / UI and contracts | Developer kit · 0.1.0 |
| <img src="ui/icons/cms.svg" alt="CMS" width="28"> | [CMS](https://github.com/pvtarget-glitch/Bazaltix-CMS) | Сайты и публикации / Websites and publishing | Версия / Version 2.14.3 |
| <img src="ui/icons/crm.svg" alt="CRM" width="28"> | [CRM](https://github.com/pvtarget-glitch/Bazaltix-CRM) | Клиенты и заказы / Customers and orders | [Stable 1.0.0](https://github.com/pvtarget-glitch/Bazaltix-CRM/releases/tag/v1.0.0) · main 1.1.0-beta.7 |
| <img src="ui/icons/forms.svg" alt="Forms" width="28"> | [Forms](https://github.com/pvtarget-glitch/Bazaltix-Forms) | Формы и ответы / Forms and surveys | [Preview](https://github.com/pvtarget-glitch/Bazaltix-Forms/blob/main/ROADMAP.md) |
| <img src="ui/icons/docs.svg" alt="Docs" width="28"> | [Docs](https://github.com/pvtarget-glitch/Bazaltix-Docs) | Документы и шаблоны / Document generation | [Preview](https://github.com/pvtarget-glitch/Bazaltix-Docs/blob/main/ROADMAP.md) |
| <img src="ui/icons/desk.svg" alt="Desk" width="28"> | [Desk](https://github.com/pvtarget-glitch/Bazaltix-Desk) | Поддержка клиентов / Customer support | [Preview](https://github.com/pvtarget-glitch/Bazaltix-Desk/blob/main/ROADMAP.md) |
| <img src="ui/icons/portal.svg" alt="Portal" width="28"> | [Portal](https://github.com/pvtarget-glitch/Bazaltix-Portal) | Кабинет клиента / Client workspace | [Preview](https://github.com/pvtarget-glitch/Bazaltix-Portal/blob/main/ROADMAP.md) |
| <img src="ui/icons/analytics.svg" alt="Analytics" width="28"> | [Analytics](https://github.com/pvtarget-glitch/Bazaltix-Analytics) | Аналитика сайтов / Web analytics | [Preview](https://github.com/pvtarget-glitch/Bazaltix-Analytics/blob/main/ROADMAP.md) |
| <img src="ui/icons/monitor.svg" alt="Monitor" width="28"> | [Monitor](https://github.com/pvtarget-glitch/Bazaltix-Monitor) | Доступность сервисов / Uptime monitoring | [Preview](https://github.com/pvtarget-glitch/Bazaltix-Monitor/blob/main/ROADMAP.md) |
| <img src="ui/icons/hub.svg" alt="Hub" width="28"> | [Hub](https://github.com/pvtarget-glitch/Bazaltix-Hub) | Приложения и личная лента / Apps and personal inbox | [Preview](https://github.com/pvtarget-glitch/Bazaltix-Hub/blob/main/ROADMAP.md) |
| <img src="ui/icons/flow.svg" alt="Flow" width="28"> | [Flow](https://github.com/pvtarget-glitch/Bazaltix-Flow) | Автоматизация / Workflow automation | [Preview](https://github.com/pvtarget-glitch/Bazaltix-Flow/blob/main/ROADMAP.md) |
| <img src="ui/icons/notify.svg" alt="Notify" width="28"> | [Notify](https://github.com/pvtarget-glitch/Bazaltix-Notify) | Уведомления Telegram и SMTP / Notification routing | [Preview 0.5.0](https://github.com/pvtarget-glitch/Bazaltix-Notify/blob/main/ROADMAP.md) |

**Planned** означает, что опубликована концепция и пока нет установочной версии. Monitor ожидает отдельной оценки. Статусы обновляются вручную.

**Planned** means that a proposal is available and no installable build has been released. Monitor is awaiting separate evaluation. Statuses are maintained manually.

## Как выбрать / Choosing a product

- Для учёта заказов достаточно CRM. Для публикации сайта достаточно CMS. [Существующий обмен заявками](docs/integrations.md) подключается отдельно.
- For work orders, start with CRM. For a website, start with CMS. [Request delivery](docs/integrations.md) is optional.
- Для автоматизаций подключите Flow → Notify. Оба приложения можно установить отдельно.
- Use Flow → Notify for routed notifications. Both applications work independently.

Личный [центр уведомлений Hub](https://github.com/pvtarget-glitch/Bazaltix-Hub#центр-уведомлений) объединяет события CRM, Docs, Portal, CMS, Analytics, Desk, Forms, Monitor, Flow и Notify по выбору пользователя.

[Рабочий стол Hub](docs/integrations.md#рабочий-стол) показывает личные назначения CRM и Desk, расписание и доступные приложения.

[Поиск в Hub](docs/integrations.md#поиск-по-приложениям) работает с CRM, Desk, Docs, Forms и CMS по отдельности и вместе.

[Карточка клиента](docs/integrations.md#карточка-клиента) объединяет заказы CRM со связанными записями Desk, Docs, Forms и CMS.

[Мастер Hub 0.31.0](https://github.com/pvtarget-glitch/Bazaltix-Hub#мастер-установки) устанавливает выбранные Compose-приложения и проверяет их запуск. Для самостоятельной установки Hub не требуется.

[Перенос приложений в Hub](https://github.com/pvtarget-glitch/Bazaltix-Hub#перенос-приложений) объединяет выбранные резервные копии и список связей в архив с паролем до 256 МиБ. На обоих хостах нужен GnuPG. После проверки набора владелец может выбрать отдельное восстановление или [замену рабочих данных](https://github.com/pvtarget-glitch/Bazaltix-Hub#замена-рабочих-данных). Агент проверяет совместимость, защищает копию перед заменой и проверяет запуск и связи. При сбое запуска он пытается вернуть данные текущего продукта. Уже переключённые приложения сохраняют изменения.

[Центр восстановления Hub](https://github.com/pvtarget-glitch/Bazaltix-Hub#восстановление-набора) проверяет выбранные локальные копии и восстанавливает их отдельно от рабочих данных. Для CRM создаётся отдельная база PostgreSQL, для SQLite — каталоги с данными и настройками. Даты копий могут различаться.

[Обслуживание в Hub](https://github.com/pvtarget-glitch/Bazaltix-Hub#обслуживание) позволяет владельцу диагностировать локальные Compose-приложения, запускать и останавливать их, перезапускать сервисы и проверять версии группой. Выбранные обновления применяются по очереди до первой ошибки. Hub и CMS обновляются отдельно.

[Автоматизации](docs/integrations.md#автоматизации) можно редактировать в Hub и отдельно в Flow. [Ключи интеграций](https://github.com/pvtarget-glitch/Bazaltix-Hub#ключи-интеграций) позволяют подключить выпуск документов и управлять общими ключами Flow. [Мастер сценариев](https://github.com/pvtarget-glitch/Bazaltix-Hub#мастер-сценариев) помогает проверить подключения до запуска.
