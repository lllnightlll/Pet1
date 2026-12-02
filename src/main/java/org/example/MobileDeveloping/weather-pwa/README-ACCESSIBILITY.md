# Accessibility: записи по шагам

Проверки Lighthouse для weather-pwa. URL: http://127.0.0.1:5500/  
Инструмент: Lighthouse 13.5.0, категория только Accessibility, axe-core 4.13.0.  
Полный отчёт шага 1: [docs/lighthouse-a11y-step1.report.html](docs/lighthouse-a11y-step1.report.html)

Ошибки на шаге 1 **не исправлялись** — сначала полный список.

---

## Шаг 1. Базовый аудит Lighthouse Accessibility

**Действие:** Analyze page load, категория Accessibility.

**Итоговый балл: 98**

### Failed (1)

| Audit | Title | Элемент | Impact |
|---|---|---|---|
| `landmark-one-main` | Document does not have a main landmark. | `<html lang="ru">` | moderate |

Нет `<main>`. Скринридер не находит основную область страницы.  
[deque: landmark-one-main](https://dequeuniversity.com/rules/axe/4.13/landmark-one-main)

### Passed (типичные пункты из задания — у нас уже зелёные)

Эти ошибки в задании названы «типичными», в этом прогоне они **не** failed:

| Audit | Почему прошло |
|---|---|
| `label` | у `#city-input` есть `<label for="city-input">City</label>` |
| `button-name` | у 📍 есть `aria-label="Current location"`; остальные кнопки с текстом |
| `color-contrast` | контраст не ниже 4.5:1 (карточка без полупрозрачного фона) |

Также passed: `document-title`, `html-has-lang`, `html-lang-valid`, `heading-order`, `meta-viewport`, `target-size`, набор aria-* проверок.

### Manual (Lighthouse не ставит автооценку)

Lighthouse предлагает проверить вручную: фокус с клавиатуры, логический tab order, landmarks, кастомные контролы. Это не failed.

### Что не трогали

`<main>` не добавляли. Исправления — со следующих шагов.

---

## Шаг 2. axe DevTools / axe-core

**Действие:** Scan ALL of my page. Движок тот же, что в расширении axe DevTools: **axe-core 4.13.0** (как в Lighthouse). URL: http://localhost:5500/

Расширение в Chrome агент поставить не может — прогон через `axe.run()` на живой странице. В Chrome можно повторить: axe DevTools → Scan ALL of my page.

### Находки axe (без искусственных ошибок)

| Rule | Help | Impact | Есть в Lighthouse? |
|---|---|---|---|
| `landmark-one-main` | Document should have one main landmark | moderate | да, failed |
| `region` | All page content should be contained by landmarks | moderate | нет (axe шире) |

`region` — контент вне landmark: `h1`, `#network-status`, `#city-input` / его label, `#photo-button`, `#shake-count`. Форма сама по себе landmark, но соседние блоки (`h1`, индикатор сети, фото, счётчик) — нет.

ARIA-ролей и битых ARIA-атрибутов axe **не** нашёл. `image-alt` на чистой странице нет.

### Проверка, что инструмент живой

Временная картинка без `alt`:

```js
const img = document.createElement('img');
img.src = 'test.png';
document.body.appendChild(img);
```

Повторный скан: **failed `image-alt`** — `Images must have alternative text`, узел `<img src="test.png">`.

`document.body.lastElementChild.remove()` — `image-alt` исчез, картинки в DOM нет. Инструмент работает, проект не «пустой» из‑за сломанного axe.

### Объединённый список (Lighthouse + axe)

| Источник | id | Суть |
|---|---|---|
| оба | `landmark-one-main` | нет `<main>` |
| только axe | `region` | контент не обёрнут в landmarks |

Список **не пустой** — шаг 3 всё равно обязателен. Пока ничего не чинили.

---

## Шаг 3. Поле ввода города: `<label>` и доступное имя

**Действие:** перед `#city-input` стоит видимый `<label for="city-input">Город</label>`. Скрытый `aria-label` не использовали — имя берётся из label.

```html
<label for="city-input">Город</label>
<input id="city-input" name="city" type="text" placeholder="London" required>
```

Стиль, чтобы подпись была на своей строке и не ломала flex-форму:

```css
label[for="city-input"] {
    display: block;
    flex: 1 0 100%;
    margin-bottom: 4px;
    font-size: 14px;
}
```

**Проверка** (http://127.0.0.1:5500/, Chrome Accessibility tree):

| Элемент | Accessibility Name | Откуда имя |
|---|---|---|
| `<input id="city-input">` role `textbox` | **Город** | `labelledby` → текст label |

axe-core 4.13.0: правило `label` — **pass** (2 узла). Ошибки «Form elements must have labels» нет.

Скринридер при фокусе: «Город, поле ввода» (VoiceOver/TalkBack; вручную на устройстве).

Скрин: [docs/a11y-label-and-card.png](docs/a11y-label-and-card.png)

---

## Шаг 4. Кнопки с эмодзи: доступные имена

Кнопка геолокации — только 📍, без видимого текста. Добавлен `aria-label`:

```html
<button type="button" id="locate-button" aria-label="Определить моё местоположение">📍</button>
```

Остальные кнопки уже с текстом (`Show`, `Сделать фото`, `Встряхнуть`, `Остановить игру`) — отдельный `aria-label` не нужен.

**Проверка** (Accessibility tree):

| Кнопка | Name | Источник |
|---|---|---|
| `#locate-button` | **Определить моё местоположение** | `aria-label` (эмодзи в contents superseded) |
| Show | Show | contents |
| Сделать фото | Сделать фото | связанный label |
| Встряхнуть | Встряхнуть | contents |
| Остановить игру | Остановить игру | contents |

axe: `button-name` — **pass** (4 видимые кнопки). `button-name` в Lighthouse не failed.

Скринридер: «Определить моё местоположение, кнопка», а не «эмодзи».

---

## Шаг 5. Контрастность текста

Карточка **не** была на `rgba(255,255,255,0.15)`. Фон явный, текст тёмный:

```css
#weather-card {
    background: #ffffff;
    color: #1a1a1a;
}
```

Норма WCAG 2.1 AA: обычный текст ≥ **4.5:1**, крупный (24px+ или 18.66px+ bold) ≥ **3:1**.

Измерение: computed `color` / `background-color` → относительная яркость WCAG. URL: http://127.0.0.1:5500/ после загрузки погоды (ОмГУ 4 корпус, −17.5 °C).

| Элемент | Текст | Цвет | Фон | Размер | Ratio | Норма | DevTools |
|---|---|---|---|---|---|---|---|
| `#place` | ОмГУ 4 корпус | `#1a1a1a` | `#ffffff` | 16px / 400 | **17.4:1** | 4.5 | зелёный |
| `#temperature` | −17.5 °C | `#1a1a1a` | `#ffffff` | 16px / 400 | **17.4:1** | 4.5 | зелёный |
| `#cache-warning` | (пусто, тот же цвет) | `#1a1a1a` | `#ffffff` | 16px / 400 | **17.4:1** | 4.5 | зелёный |
| `#geo-foreground-warning` до правки | (пусто; цвет бы сработал при гео) | `#b26a00` | `#ffffff` | 16px / 400 | **4.24:1** | 4.5 | красный |
| `#geo-foreground-warning` после | тот же | `#8a4b00` | `#ffffff` | 16px / 400 | **6.8:1** | 4.5 | зелёный |
| `#network-status` (не карточка) | Online | `#ffffff` | `#2e7d32` | 16px / 400 | **5.13:1** | 4.5 | зелёный |
| `label[for="city-input"]` | Город | `#000` / `#111` | `#ffffff` | 14px / 400 | **21:1** | 4.5 | зелёный |

На карточке место и температура уже были в норме (17.4:1), полупрозрачный фон не трогали. Предупреждение гео было **ниже 4.5:1** — цвет с `#b26a00` на `#8a4b00`.

axe: `color-contrast` — **pass** (12 узлов). `label` и `button-name` тоже pass. Остаются с шага 2: `landmark-one-main`, `region` (не чинили).

---

## Шаг 6. Видимый клавиатурный фокус (`:focus-visible`)

**Что такое фокус.** Фокус — какой элемент сейчас принимает ввод с клавиатуры (и часто скринридера). Только один элемент в документе в фокусе. Tab / Shift+Tab двигают его по интерактивным контролам. Скринридер читает имя именно этого элемента. Если обводка снята (`outline: none`) без замены, пользователь клавиатуры не видит, где он находится.

**Действие:** в нашем CSS **не было** `outline: none` — браузерный outline был, но тонкий. По заданию всё равно добавили заметную жёлтую обводку. `:focus-visible` — обводка при Tab, не при клике мышью (у кнопок). У спрятанного file input камеры обводка на видимом label через `:focus-within`.

```css
:focus-visible {
    outline: 3px solid #ffd166;
    outline-offset: 2px;
}

button:focus-visible,
input:focus-visible,
a:focus-visible {
    outline: 3px solid #ffd166;
    outline-offset: 2px;
}

.button-like:focus-within {
    outline: 3px solid #ffd166;
    outline-offset: 2px;
}
```

**Проверка** (http://127.0.0.1:5500/, Chrome):

| Контрол | Tab / `:focus-visible` | Клик мышью |
|---|---|---|
| `#city-input` | обводка `3px solid #ffd166`, offset 2px | поле остаётся активным; у текста браузер часто тоже показывает `:focus-visible` |
| Show, 📍, Встряхнуть, Остановить игру | та же жёлтая обводка | `outline: none` — кольца нет |
| «Сделать фото» | кольцо на label (`:focus-within`) | без кольца |

Скриншоты: [город](docs/a11y-focus-city.png), [Show](docs/a11y-focus-show.png), [Встряхнуть](docs/a11y-focus-shake.png), [клик мышью без обводки](docs/a11y-focus-mouse-none.png).

---

## Шаг 7. Модалка «О приложении» (`<dialog>`)

**Действие:** кнопка «О приложении» и нативный `<dialog>`. `showModal()` даёт focus trap, `::backdrop` и закрытие по Escape. Имя в Accessibility — заголовок через `aria-labelledby`.

```html
<button type="button" id="about-button">О приложении</button>

<dialog id="about-dialog" aria-labelledby="about-dialog-title">
    <h2 id="about-dialog-title">О приложении «Погода»</h2>
    …
    <button type="button" id="about-close-button">Закрыть</button>
</dialog>
```

`AboutDialog` в `app.js`: click → `showModal()`, «Закрыть» и событие `close` → фокус обратно на `#about-button`.

**Проверка** (http://127.0.0.1:5500/):

| Действие | Результат |
|---|---|
| Tab до «О приложении», Enter / click | `dialog.open === true`, фокус на «Закрыть» |
| Tab внутри | фокус остаётся на «Закрыть» (единственный tab stop в модалке) |
| Escape / `close()` | модалка закрыта, фокус на «О приложении» |
| DevTools Accessibility у `<dialog>` | role **dialog**, Name **О приложении «Погода»**, `modal: true` |

axe-core 4.13.0:

- закрытая модалка: те же `landmark-one-main` и `region`, **новых** ошибок нет (`button-name`, `color-contrast` pass);
- открытая: нарушений нет (остальной контент за модалкой не сканируется как страница без landmark).

Скриншоты: [модалка](docs/a11y-about-dialog.png), [страница с backdrop](docs/a11y-about-page.png), [фокус вернулся на кнопку](docs/a11y-about-focus-back.png).

---

## Шаг 8. Live-region индикатора сети

**Проблема:** текст «Онлайн» / «Офлайн» менялся, скринридер об этом не знал.

**Действие:** `#network-status` стоит в HTML сразу (пустой `div`) с `aria-live="polite"`. JS только меняет `textContent` того же узла — не создаёт регион после смены сети. `aria-hidden` нет. Сняли `:empty { display: none }`: скрытая live-region не объявляет.

```html
<div id="network-status" aria-live="polite"></div>
```

Тексты: `🟢 Онлайн` / `🔴 Офлайн`.

**Проверка** (DevTools → Network → Offline, Accessibility у `#network-status`):

| Состояние | Текст | aria-live | aria-hidden |
|---|---|---|---|
| онлайн | 🟢 Онлайн | polite | нет |
| офлайн | 🔴 Офлайн | polite | нет |

Узел тот же, что был в DOM до смены текста. Скринридер должен объявить «Офлайн».

Скриншоты: [онлайн](docs/a11y-network-online.png), [офлайн](docs/a11y-network-offline.png).

---

## Шаг 9. `prefers-reduced-motion`

**Действие:** медиазапрос для пользователей с вестибулярными расстройствами (OS: Reduce motion). В базовых стилях есть анимации: модалка (0.28s fade/scale), кнопки (0.15s), индикатор сети (0.35s), карточка `weather-shuffle` 0.6s. При `reduce` длительности становятся 0.01ms.

```css
@media (prefers-reduced-motion: reduce) {
    *,
    *::before,
    *::after {
        animation-duration: 0.01ms !important;
        animation-iteration-count: 1 !important;
        transition-duration: 0.01ms !important;
        scroll-behavior: auto !important;
    }
}
```

Темы в приложении нет — проверка через встряску карточки и открытие модалки.

**Проверка** (DevTools → More tools → Rendering → Emulate CSS media feature `prefers-reduced-motion`):

| Эмуляция | `matchMedia('(prefers-reduced-motion: reduce)')` | `#weather-card.is-shuffling` `animation-duration` |
|---|---|---|
| нет / `no-preference` | false | **0.6s** |
| `reduce` | true | **0.01ms** (`1e-05s`) |
| эмуляцию сняли | false | снова **0.6s** |

Модалка при `reduce` открывается без видимой анимации (`transition-duration` / `animation-duration` у `<dialog>` тоже 0.01ms).

Скрин при `reduce`: [docs/a11y-reduced-motion.png](docs/a11y-reduced-motion.png).

---

## Шаг 10. Повторный Lighthouse + axe и ручные проверки

Чтобы закрыть ошибки шага 1–2, весь видимый контент обёрнут в `<main>` (скрипты снаружи).

**Lighthouse 13.5.0** (только Accessibility, axe-core 4.13.0), URL: http://host.docker.internal:5500/  
**Балл: 100.** Failed: **0**. `landmark-one-main`, `label`, `button-name`, `color-contrast` — pass.  
Отчёт: [docs/lighthouse-a11y-final.report.html](docs/lighthouse-a11y-final.report.html)

**axe-core 4.13.0** (`axe.run` = Scan ALL of my page): **0 violations** (закрытая и открытая модалка). Pass: `label`, `button-name`, `color-contrast`, `landmark-one-main`, `region`.

### Проверка 1 — клавиатура (Tab / Shift+Tab / Enter / Escape)

Порядок: О приложении → Город → Show → 📍 → Сделать фото → Встряхнуть → Остановить игру.  
На каждом: обводка `3px solid #ffd166`. Enter на «О приложении» открывает модалку, фокус на «Закрыть». Tab не уходит на поле города. Escape / close — фокус снова на «О приложении». Скрытая «Отправить» в tab order не попадает.

### Проверка 2 — скринридер

На устройстве: VoiceOver / TalkBack, сценарий ввод города → Show → модалка → сеть. Здесь проверено дерево Accessibility (то, что читает скринридер):

| Элемент | Name / свойство |
|---|---|
| поле города | **Город** |
| 📍 | **Определить моё местоположение** |
| модалка | role `dialog`, **О приложении «Погода»** |
| `#network-status` | `aria-live="polite"`, текст 🟢 Онлайн → 🔴 Офлайн |

Повторите голосом на телефоне: «Город, поле ввода», имя кнопки, заголовок диалога, объявление «Офлайн».

### Проверка 3 — контраст (повторно)

Норма: обычный ≥ 4.5:1, крупный ≥ 3:1.

| Элемент | Ratio | Норма | Итог |
|---|---|---|---|
| h1 Weather (25.6px bold) | 18.88:1 | 3 | pass |
| label Город | 18.88:1 | 4.5 | pass |
| #place / #temperature | 17.4:1 | 4.5 | pass |
| #geo-foreground-warning `#8a4b00` | 6.8:1 | 4.5 | pass |
| 🟢 Онлайн (белый на `#2e7d32`) | 5.13:1 | 4.5 | pass |
| кнопки / Shakes | ≥18:1 | 4.5 | pass |
| заголовок модалки (19.2px bold) | 18.88:1 | 3 | pass |

### Сводная таблица

| Что проверяем | Инструмент | Ожидаемый результат | Факт |
|---|---|---|---|
| Поле города имеет имя | Accessibility tree | Name = «Город» | **Город** |
| Кнопки-эмодзи имеют имена | Accessibility tree | Name = «Определить моё местоположение» | **Определить моё местоположение** |
| Контраст текста | DevTools Contrast ratio | ≥ 4.5:1 (крупный ≥ 3:1) | все элементы в норме, мин. 5.13:1 |
| Фокус виден | Tab | Заметная обводка | `3px #ffd166` на каждом контроле |
| Модалка удерживает фокус | Tab внутри `<dialog>` | Фокус не выходит | Tab остаётся на «Закрыть»; Escape возвращает на кнопку |
| Статус сети объявляется | aria-live | Атрибут есть, текст меняется | `polite`, 🟢 Онлайн → 🔴 Офлайн, не `aria-hidden` |
| Анимации отключаются | Emulate prefers-reduced-motion | Анимации исчезают | shuffle/dialog 0.6s/0.28s → **0.01ms** |
| Автоматический аудит | Lighthouse + axe | 0 ошибок Accessibility | **Lighthouse 100, axe 0 violations** |
