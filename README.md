# Bazaltix Foundation

**0.1.0 · Набор для разработчиков** · [Каталог всех проектов / Catalog](CATALOG.md) · [Дорожная карта](ROADMAP.md) · [Интеграции](docs/integrations.md)

Каждое приложение Bazaltix можно установить отдельно. Foundation задаёт общие правила интерфейса и обмена данными. Для работы приложений не нужен постоянно запущенный сервер Foundation, единый аккаунт или Hub.

![Демонстрация оформления CRM в тёмной теме](docs/preview.png)

[Notify](https://github.com/pvtarget-glitch/Bazaltix-Notify) использует янтарный акцент и принимает события от Flow. [Настройка маршрутов](docs/integrations.md#notify).

## Закрытый демостенд

[Установка на Linux VPS](demo/README.md) · [Версии 11 приложений](demo/versions.json) · [Проверка готовности](demo/AUDIT.md)

Установщик запускает каждый продукт в своём проекте Docker Compose. В CRM появятся два тестовых заказа, в CMS — сайт из 37 страниц. Доступ через SSH-туннель. Интеграции подключаются по выбору владельца.

## Посмотреть интерфейс

На Linux Mint выполните

```bash
git clone https://github.com/pvtarget-glitch/Bazaltix-Foundation.git
cd Bazaltix-Foundation
xdg-open index.html
```

Можно также открыть [index.html](index.html) локально двойным щелчком. На странице доступны одиннадцать продуктов и две темы. При переключении меняются название вкладки, значок приложения и акцентный цвет. Кнопка подключения имитирует смену состояния. Данные не покидают браузер.

## Начать приложение

Для создания отдельного статического проекта достаточно Python 3.10+.

```bash
python3 tools/start.py forms ../forms-demo
xdg-open ../forms-demo/index.html
```

Команда создаёт новую папку с HTML, локальными стилями, значком и манифестом в `.well-known/bazaltix.json`. Существующие каталоги не перезаписываются. Папку можно переместить без Foundation. Это заготовка интерфейса, бизнес-логику Forms предстоит разработать отдельно.

## Использовать оформление

Для PHP и обычного HTML скопируйте папку ui, подключите CSS и укажите продукт и тему.

```html
<link rel="stylesheet" href="ui/bazaltix.css">
<section data-bz="cms" data-theme="light">
  <article class="bz-card">
    <h2>Настройки сайта</h2>
    <button type="submit" class="bz-button bz-primary">Сохранить</button>
  </article>
</section>
```

В Vue 3 используйте те же атрибуты на родительском элементе и импортируйте стили и компоненты из скопированной папки.

```vue
<script setup lang="ts">
import './ui/bazaltix.css'
import BzCard from './ui/BzCard.vue'
import BzButton from './ui/BzButton.vue'
</script>
<template>
  <main data-bz="crm" data-theme="dark">
    <BzCard title="Заказы">
      <BzButton primary type="submit">Сохранить</BzButton>
    </BzCard>
  </main>
</template>
```

Значения `data-bz` — crm, cms, forms, docs, desk, analytics, portal, monitor, hub, flow, notify. Доступны темы dark и light. Цвет дополняет название и значок. Успех, предупреждение и ошибка имеют собственные цвета и должны сопровождаться текстом.

[Каталог продуктов](ui/products.json) задаёт название, акцент, назначение и SVG-контур. После правок выполните `python3 tools/build.py` и добавьте обновлённые CSS, JS и SVG в тот же коммит. Генератор выбирает контрастный цвет надписи на основной кнопке.

## Контракты и проверки

- [Манифест приложения](contracts/manifest.schema.json) и [автономный пример](starter/manifest.json).
- [Заявка для CRM 1.0.0](contracts/cms-request.schema.json) и [тестовые данные](contracts/cms-request.example.json).
- [Текущий API, предложенный протокол, повторы и отзыв доступа](docs/integrations.md).

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python tools/build.py --check
python tools/validate.py manifest starter/manifest.json
python tools/validate.py cms-request contracts/cms-request.example.json --now 1800000000
python -m unittest discover -s tests
```

Для проверки интерфейса в Chromium дополнительно выполните

```bash
python -m pip install playwright
python -m playwright install chromium
python tests/browser.py
```

Тест проверяет обе темы для одиннадцати продуктов на ширине 360 и 1280 пикселей. Ключ `--capture` обновляет снимок для README.

## Следующий этап

Проверить общие стили и прямую доставку заявок в [CRM](https://github.com/pvtarget-glitch/Bazaltix-CRM) и [CMS](https://github.com/pvtarget-glitch/Bazaltix-CMS). Сохранить возможность работы существующего моста на период перехода. После проверки перейти к самостоятельному конструктору Forms.
