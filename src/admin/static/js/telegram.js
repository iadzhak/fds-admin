import QRCode from './qrcode.js';

const root = document.querySelector('#telegram');
const status = root.querySelector('#tg-status');
const methods = root.querySelector('#tg-methods');
const form = root.querySelector('form');
const input = form.querySelector('input');
const submit = form.querySelector('button');
const cancel = root.querySelector('#tg-cancel');
const logout = root.querySelector('#tg-logout');
const retry = root.querySelector('#tg-retry');
const canvas = root.querySelector('canvas');
const fields = {
    bot: ['Токен бота', 'password', 'off'],
    phone: ['Номер телефона', 'tel', 'tel'],
    code: ['Код из Telegram', 'text', 'one-time-code'],
    password: ['Облачный пароль Telegram', 'password', 'current-password'],
};
let step;
let phone;
let hash;
let active;

function reset() {
    logout.hidden = true;
    form.hidden = methods.hidden = cancel.hidden = canvas.hidden = retry.hidden = true;
    input.value = '';
    phone = hash = step = null;
    canvas.width = 0;
}

function choose() {
    reset();
    status.textContent = 'Telegram не подключён.';
    methods.hidden = false;
}

function showField(name) {
    step = name;
    methods.hidden = canvas.hidden = true;
    cancel.hidden = form.hidden = false;
    const [label, type, autocomplete] = fields[name];
    form.querySelector('label').textContent = label;
    input.type = type;
    input.autocomplete = autocomplete;
    input.inputMode = name === 'code' ? 'numeric' : '';
    input.value = '';
    input.focus();
}

async function health() {
    reset();
    status.textContent = 'Проверяем подключение…';
    try {
        const response = await fetch(root.dataset.health, {cache: 'no-store'});
        if (!response.ok) throw new Error();
        const result = await response.json();
        if (result.status === 'offline') return choose();
        const {id, username} = result.client;
        status.textContent = 'Telegram подключён: ' + (username ? '@' + username + ', ' : '') + 'ID ' + id;
        logout.hidden = false;
    } catch {
        status.textContent = 'Не удалось проверить подключение.';
        retry.hidden = false;
    }
}

function drawQR(url) {
    const qr = new QRCode(-1, 1);
    qr.addData(url);
    qr.make();
    const scale = 5;
    canvas.width = canvas.height = (qr.moduleCount + 8) * scale;
    const ctx = canvas.getContext('2d');
    ctx.fillStyle = 'white';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.fillStyle = 'black';
    for (let row = 0; row < qr.moduleCount; row++) {
        for (let col = 0; col < qr.moduleCount; col++) {
            if (qr.isDark(row, col)) ctx.fillRect((col + 4) * scale, (row + 4) * scale, scale, scale);
        }
    }
    canvas.hidden = false;
}

async function readQR(response, signal) {
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = '';
    while (true) {
        const {done, value} = await reader.read();
        signal.throwIfAborted();
        if (done) throw new Error('Соединение прервано. Начните вход заново.');
        const lines = (buffer + value).split('\n');
        buffer = lines.pop();
        for (const line of lines) {
            const event = JSON.parse(line);
            if (event.error) throw new Error(event.retry_after ? 'Повторите через ' + event.retry_after + ' с.' : event.error);
            if (event.next_step !== 'scan_qr') return event;
            drawQR(event.qr_url);
            status.textContent = 'В Telegram откройте Настройки → Устройства → Подключить устройство и отсканируйте код.';
        }
    }
}

async function send(name) {
    if (active) return;
    const controller = new AbortController();
    active = controller;
    submit.disabled = true;
    cancel.disabled = name !== 'qr';
    status.textContent = 'Ожидаем ответ Telegram…';
    try {
        const options = {method: 'POST', signal: controller.signal};
        if (name !== 'qr') {
            let payload = {[name]: input.value};
            if (name === 'bot') payload = {bot_token: input.value};
            if (name === 'phone') phone = input.value;
            if (name === 'code') Object.assign(payload, {phone, phone_code_hash: hash});
            options.headers = {'Content-Type': 'application/json'};
            options.body = JSON.stringify(payload);
        }
        const response = await fetch(root.dataset[name], options);
        if (response.status === 409) return await health();
        if (!response.ok) {
            const {detail} = await response.json();
            if (detail?.next_step === 'enter_phone') showField('phone');
            if (response.status === 429) throw new Error('Повторите через ' + response.headers.get('Retry-After') + ' с.');
            throw new Error(detail?.message || (typeof detail === 'string' ? detail : 'Проверьте введённые данные.'));
        }
        const result = name === 'qr' ? await readQR(response, controller.signal) : await response.json();
        controller.signal.throwIfAborted();
        status.textContent = '';
        if (result.next_step === 'enter_code') {
            hash = result.phone_code_hash;
            showField('code');
        } else if (result.next_step === 'enter_password') {
            showField('password');
        } else {
            await health();
        }
    } catch (error) {
        if (controller.signal.aborted) return;
        if (name === 'qr') choose();
        status.textContent = error.message;
    } finally {
        controller.abort();
        if (active === controller) {
            active = null;
            cancel.disabled = submit.disabled = false;
        }
    }
}

methods.onclick = event => {
    const name = event.target.dataset.method;
    if (!name || active || methods.hidden) return;
    status.textContent = '';
    if (name === 'qr') {
        step = name;
        methods.hidden = true;
        cancel.hidden = false;
        send(name);
    } else {
        showField(name);
    }
};
form.onsubmit = event => {
    event.preventDefault();
    if (!form.hidden) send(step);
};
cancel.onclick = () => {
    active?.abort();
    active = null;
    cancel.disabled = submit.disabled = false;
    choose();
};
logout.onclick = async () => {
    if (logout.hidden || logout.disabled) return;
    logout.disabled = true;
    try {
        const response = await fetch(root.dataset.logout, {cache: 'no-store'});
        if (!response.ok) throw new Error();
        await health();
    } catch {
        logout.hidden = true;
        status.textContent = 'Не удалось подтвердить выход. Проверьте подключение.';
        retry.hidden = false;
    } finally {
        logout.disabled = false;
    }
};
retry.onclick = health;
health();
