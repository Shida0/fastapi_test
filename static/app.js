// Конфигурация
const API_BASE = '/api';

// Состояние
let currentUser = null;
let allProducts = [];
let currentProduct = null;
let userOrders = [];

// ---------- Вспомогательные функции ----------
const setToken = (token) => localStorage.setItem('access_token', token);
const getToken = () => localStorage.getItem('access_token');
const removeToken = () => localStorage.removeItem('access_token');

const showAuthMessage = (text, type = 'error') => {
    const msgDiv = document.getElementById('auth-message');
    msgDiv.textContent = text;
    msgDiv.className = `message ${type}`;
    setTimeout(() => { msgDiv.textContent = ''; msgDiv.className = 'message'; }, 3000);
};

const showProductMessage = (text, type = 'error') => {
    const msgDiv = document.getElementById('product-message');
    msgDiv.textContent = text;
    msgDiv.className = `message ${type}`;
    setTimeout(() => { msgDiv.textContent = ''; msgDiv.className = 'message'; }, 3000);
};

// ---------- Переключение видов ----------
const showAuthView = () => {
    document.getElementById('auth-view').style.display = 'block';
    document.getElementById('app-view').style.display = 'none';
};

const showAppView = () => {
    document.getElementById('auth-view').style.display = 'none';
    document.getElementById('app-view').style.display = 'block';
};

// Переключение между разделами внутри приложения
const showView = (viewName) => {
    document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
    const view = document.getElementById(viewName + '-view');
    if (view) {
        view.classList.add('active');
    }
    if (viewName === 'catalog') {
        fetchProducts();
    }
    if (viewName === 'orders') {
        fetchOrders();
    }
};

// Специально для детального просмотра
const showProductDetail = async (productId) => {
    try {
        const res = await fetch(`${API_BASE}/catalog/${productId}`);
        if (res.ok) {
            currentProduct = await res.json();
            displayProductDetail(currentProduct);
            document.querySelectorAll('.view').forEach(v => v.classList.remove('active'));
            document.getElementById('product-detail-view').classList.add('active');
        } else {
            showProductMessage('Товар не найден', 'error');
        }
    } catch (e) {
        showProductMessage('Ошибка загрузки', 'error');
    }
};

const hideDetail = () => {
    showView('catalog');
};

// ---------- Переключение табов (логин/регистрация) ----------
document.getElementById('show-login').addEventListener('click', () => {
    document.getElementById('login-form').classList.add('active');
    document.getElementById('register-form').classList.remove('active');
    document.getElementById('show-login').classList.add('active');
    document.getElementById('show-register').classList.remove('active');
});

document.getElementById('show-register').addEventListener('click', () => {
    document.getElementById('register-form').classList.add('active');
    document.getElementById('login-form').classList.remove('active');
    document.getElementById('show-register').classList.add('active');
    document.getElementById('show-login').classList.remove('active');
});

// ---------- Регистрация ----------
window.register = async () => {
    const name = document.getElementById('reg-username').value.trim();
    const password = document.getElementById('reg-password').value.trim();
    const isSeller = document.getElementById('reg-is-seller').checked;

    if (!name || !password) {
        showAuthMessage('Заполните все поля!', 'error');
        return;
    }

    try {
        const res = await fetch(`${API_BASE}/auth/register`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, password, is_seller: isSeller })
        });
        const data = await res.json();
        if (res.ok) {
            setToken(data.access_token);
            await fetchUser();
        } else {
            showAuthMessage(data.detail || 'Ошибка регистрации', 'error');
        }
    } catch (e) {
        showAuthMessage('Сетевая ошибка', 'error');
    }
};

// ---------- Вход ----------
window.login = async () => {
    const name = document.getElementById('login-username').value.trim();
    const password = document.getElementById('login-password').value.trim();

    if (!name || !password) {
        showAuthMessage('Введите имя и пароль!', 'error');
        return;
    }

    try {
        const res = await fetch(`${API_BASE}/auth/login`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, password })
        });
        const data = await res.json();
        if (res.ok) {
            setToken(data.access_token);
            await fetchUser();
        } else {
            showAuthMessage(data.detail || 'Неверные данные', 'error');
        }
    } catch (e) {
        showAuthMessage('Сетевая ошибка', 'error');
    }
};

// ---------- Выход ----------
window.logout = () => {
    removeToken();
    currentUser = null;
    allProducts = [];
    userOrders = [];
    showAuthView();
    document.getElementById('login-username').value = '';
    document.getElementById('login-password').value = '';
    document.getElementById('reg-username').value = '';
    document.getElementById('reg-password').value = '';
    document.getElementById('reg-is-seller').checked = false;
};

// ---------- Получение текущего пользователя ----------
const fetchUser = async () => {
    const token = getToken();
    if (!token) {
        showAuthView();
        return;
    }

    try {
        const res = await fetch(`${API_BASE}/auth/me`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
            currentUser = await res.json();
            displayUserInfo();
            if (currentUser.is_seller) {
                document.getElementById('add-product-nav').style.display = 'block';
            }
            showAppView();
            showView('catalog');
        } else {
            removeToken();
            showAuthView();
            showAuthMessage('Сессия истекла', 'error');
        }
    } catch (e) {
        showAuthView();
        showAuthMessage('Ошибка соединения', 'error');
    }
};

const displayUserInfo = () => {
    document.getElementById('user-name').textContent = currentUser.name;
    document.getElementById('user-badge').textContent = currentUser.is_seller ? 'Продавец' : 'Покупатель';
    document.getElementById('user-id').textContent = currentUser.id;
    document.getElementById('user-seller').textContent = currentUser.is_seller ? 'Да' : 'Нет';
    document.getElementById('user-created').textContent = new Date(currentUser.created_at).toLocaleString('ru-RU');
};

// ---------- Работа с товарами ----------
const fetchProducts = async (searchTerm = '') => {
    try {
        let url = `${API_BASE}/catalog/all`;
        if (searchTerm) {
            url = `${API_BASE}/catalog/search?title=${encodeURIComponent(searchTerm)}`;
        }
        const res = await fetch(url);
        if (res.ok) {
            allProducts = await res.json();
            renderProducts(allProducts);
        } else {
            showProductMessage('Ошибка загрузки товаров', 'error');
        }
    } catch (e) {
        showProductMessage('Сетевая ошибка', 'error');
    }
};

const renderProducts = (products) => {
    const container = document.getElementById('products-container');
    if (!products.length) {
        container.innerHTML = '<p style="color:#aaa; text-align:center;">Товаров пока нет</p>';
        return;
    }
    container.innerHTML = products.map(p => `
        <div class="product-card" onclick="showProductDetail(${p.id})">
            <h3>${p.name}</h3>
            <div class="price">${p.price} ₽</div>
            <div class="seller">Продавец ID: ${p.seller_id}</div>
        </div>
    `).join('');
};

window.searchProducts = () => {
    const term = document.getElementById('search-input').value.trim();
    fetchProducts(term);
};

// ---------- Добавление товара ----------
window.addProduct = async () => {
    const name = document.getElementById('product-name').value.trim();
    const description = document.getElementById('product-description').value.trim();
    const price = parseInt(document.getElementById('product-price').value);

    if (!name || !description || !price) {
        showProductMessage('Заполните все поля!', 'error');
        return;
    }

    const token = getToken();
    if (!token) return;

    try {
        const res = await fetch(`${API_BASE}/catalog/add`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ name, description, price })
        });

        if (res.ok) {
            const newProduct = await res.json();
            showProductMessage('Товар добавлен!', 'success');
            if (!currentUser.is_seller) {
                currentUser.is_seller = true;
                displayUserInfo();
                document.getElementById('add-product-nav').style.display = 'block';
            }
            document.getElementById('product-name').value = '';
            document.getElementById('product-description').value = '';
            document.getElementById('product-price').value = '';
            showView('catalog');
        } else {
            const err = await res.json();
            showProductMessage(err.detail || 'Ошибка', 'error');
        }
    } catch (e) {
        showProductMessage('Сетевая ошибка', 'error');
    }
};

// ---------- Детальный просмотр ----------
const displayProductDetail = (product) => {
    const isOwner = currentUser && currentUser.id === product.seller_id;

    const detailHtml = `
        <h2>${product.name}</h2>
        <div class="detail-meta">
            <span>ID: ${product.id}</span>
            <span>Продавец ID: ${product.seller_id}</span>
        </div>
        <div class="detail-description">${product.description}</div>
        <div class="price" style="font-size: 2.5rem;">${product.price} ₽</div>
        <div class="action-buttons">
            <button class="glow-button small" onclick="buyProduct(${product.id})">Купить</button>
            ${isOwner ? `
                <button class="glow-button small" onclick="showEditForm()">Редактировать</button>
                <button class="glow-button small logout" onclick="deleteProduct()">Удалить</button>
            ` : ''}
        </div>
    `;
    document.getElementById('detail-content').innerHTML = detailHtml;
    document.getElementById('edit-form-container').classList.add('hidden');
};

// ---------- Редактирование ----------
window.showEditForm = () => {
    if (!currentProduct) return;
    document.getElementById('edit-name').value = currentProduct.name;
    document.getElementById('edit-description').value = currentProduct.description;
    document.getElementById('edit-price').value = currentProduct.price;
    document.getElementById('edit-form-container').classList.remove('hidden');
};

window.cancelEdit = () => {
    document.getElementById('edit-form-container').classList.add('hidden');
};

window.updateProduct = async () => {
    if (!currentProduct) return;
    const name = document.getElementById('edit-name').value.trim();
    const description = document.getElementById('edit-description').value.trim();
    const price = parseInt(document.getElementById('edit-price').value);

    if (!name || !description || !price) {
        showProductMessage('Заполните все поля!', 'error');
        return;
    }

    const token = getToken();
    if (!token) return;

    try {
        const res = await fetch(`${API_BASE}/catalog/update/${currentProduct.id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ name, description, price })
        });

        if (res.ok) {
            const updated = await res.json();
            currentProduct = updated;
            displayProductDetail(updated);
            showProductMessage('Товар обновлён', 'success');
            await fetchProducts();
        } else {
            const err = await res.json();
            showProductMessage(err.detail || 'Ошибка обновления', 'error');
        }
    } catch (e) {
        showProductMessage('Сетевая ошибка', 'error');
    }
};

// ---------- Удаление товара ----------
window.deleteProduct = async () => {
    if (!currentProduct) return;
    if (!confirm('Удалить товар?')) return;

    const token = getToken();
    if (!token) return;

    try {
        const res = await fetch(`${API_BASE}/catalog/delete/${currentProduct.id}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });

        if (res.ok) {
            showProductMessage('Товар удалён', 'success');
            showView('catalog');
        } else {
            const err = await res.json();
            showProductMessage(err.detail || 'Ошибка удаления', 'error');
        }
    } catch (e) {
        showProductMessage('Сетевая ошибка', 'error');
    }
};

// ---------- Заказы ----------
// Создание заказа
const createOrder = async (productIds) => {
    if (!productIds || productIds.length === 0) {
        showProductMessage('Нет товаров для заказа', 'error');
        return;
    }
    const token = getToken();
    if (!token) return;

    try {
        const res = await fetch(`${API_BASE}/orders/add`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({ user_id: currentUser.id, product_ids: productIds })
        });

        if (res.ok) {
            const newOrder = await res.json();
            showProductMessage('Заказ оформлен!', 'success');
            // Если мы в разделе заказов, обновим список
            if (document.getElementById('orders-view').classList.contains('active')) {
                fetchOrders();
            }
        } else {
            const err = await res.json();
            showProductMessage(err.detail || 'Ошибка создания заказа', 'error');
        }
    } catch (e) {
        showProductMessage('Сетевая ошибка', 'error');
    }
};

// Глобальная функция для покупки (вызывается из кнопки)
window.buyProduct = (productId) => {
    createOrder([productId]);
};

// Загрузка заказов
const fetchOrders = async () => {
    const token = getToken();
    if (!token) return;

    try {
        const res = await fetch(`${API_BASE}/orders/all`, {
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
            userOrders = await res.json();
            renderOrders(userOrders);
        } else {
            document.getElementById('orders-container').innerHTML = '<p class="error">Ошибка загрузки заказов</p>';
        }
    } catch (e) {
        document.getElementById('orders-container').innerHTML = '<p class="error">Сетевая ошибка</p>';
    }
};

// Отображение заказов
const renderOrders = (orders) => {
    const container = document.getElementById('orders-container');
    if (!orders.length) {
        container.innerHTML = '<p style="color:#aaa; text-align:center;">У вас пока нет заказов</p>';
        return;
    }
    container.innerHTML = orders.map(order => `
        <div class="order-card">
            <div class="order-header">
                <span>Заказ №${order.id}</span>
                <span>${new Date(order.created_at).toLocaleDateString()}</span>
            </div>
            <div class="order-products">
                Товары: ${order.product_ids.join(', ')}
            </div>
            <button class="glow-button small" onclick="deleteOrder(${order.id})" style="margin-top:0.5rem;">Удалить</button>
        </div>
    `).join('');
};

// Удаление заказа
window.deleteOrder = async (orderId) => {
    if (!confirm('Удалить заказ?')) return;
    const token = getToken();
    if (!token) return;

    try {
        const res = await fetch(`${API_BASE}/orders/delete/${orderId}`, {
            method: 'DELETE',
            headers: { 'Authorization': `Bearer ${token}` }
        });
        if (res.ok) {
            showProductMessage('Заказ удалён', 'success');
            fetchOrders();
        } else {
            const err = await res.json();
            showProductMessage(err.detail || 'Ошибка удаления', 'error');
        }
    } catch (e) {
        showProductMessage('Сетевая ошибка', 'error');
    }
};

// ---------- Инициализация ----------
document.addEventListener('DOMContentLoaded', () => {
    fetchUser();
});