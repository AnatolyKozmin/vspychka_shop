<template>
  <div class="order-page">
    <header class="header">
      <router-link to="/" class="back">← На главную</router-link>
      <h1 class="page-title">Заказ продуктов</h1>
    </header>

    <div class="layout">
      <aside class="sidebar sidebar-categories">
        <h2 class="sidebar-title">Категории</h2>
        <nav class="categories-list">
          <button
            type="button"
            class="category-btn"
            :class="{ active: selectedCategoryId === null }"
            @click="selectedCategoryId = null"
          >
            Все товары
          </button>
          <button
            v-for="cat in categories"
            :key="cat.id"
            type="button"
            class="category-btn"
            :class="{ active: selectedCategoryId === cat.id }"
            @click="selectedCategoryId = cat.id"
          >
            {{ cat.name }}
          </button>
        </nav>
      </aside>

      <main class="main">
        <div v-if="loading" class="loading">Загрузка...</div>
        <div v-else-if="!filteredProducts.length" class="empty">В этой категории пока нет товаров.</div>
        <div v-else class="products-grid">
          <article
            v-for="product in filteredProducts"
            :key="product.id"
            class="product-card"
          >
            <div class="product-image-wrap">
              <img
                v-if="product.image_url && !imageFailed.has(product.id)"
                :src="imageSrc(product.image_url)"
                :alt="product.name"
                class="product-image"
                loading="lazy"
                @error="onProductImageError(product.id)"
              />
              <div v-else class="product-image product-image-placeholder">
                <span class="placeholder-letter">{{ product.name.charAt(0) }}</span>
              </div>
            </div>
            <div class="product-info">
              <h3 class="product-name">{{ product.name }}</h3>
              <p v-if="product.price > 0" class="product-price">{{ product.price }} ₽</p>
              <p v-if="product.max_quantity != null" class="product-limit">макс. {{ product.max_quantity }} шт.</p>
              <div class="quantity" v-if="cart.get(product.id)">
                <button
                  type="button"
                  class="qty-btn"
                  @click="changeQty(product, -1)"
                >−</button>
                <span class="qty-num">{{ cart.get(product.id) }}</span>
                <button
                  type="button"
                  class="qty-btn"
                  @click="changeQty(product, 1)"
                  :disabled="atLimit(product)"
                >+</button>
              </div>
              <button
                v-else
                type="button"
                class="add-btn"
                @click="addToCart(product)"
                :disabled="product.max_quantity === 0"
              >
                В корзину
              </button>
            </div>
          </article>
        </div>
      </main>

      <aside class="sidebar sidebar-cart">
        <h2 class="sidebar-title">Корзина</h2>
        <div v-if="!cart.size" class="cart-empty">
          <img src="/clear_cart.png" alt="Корзина пуста" class="cart-empty-image" />
          <p class="cart-empty-hint">Добавьте товары из каталога.</p>
        </div>
        <div v-else class="cart-list">
          <div
            v-for="[productId, qty] in cartEntries"
            :key="productId"
            class="cart-item"
          >
            <span class="cart-item-name">{{ productName(productId) }}</span>
            <div class="cart-item-qty">
              <button
                type="button"
                class="qty-btn small"
                @click="changeQtyById(productId, -1)"
              >−</button>
              <span>{{ qty }}</span>
              <button
                type="button"
                class="qty-btn small"
                @click="changeQtyById(productId, 1)"
                :disabled="atLimitById(productId)"
              >+</button>
            </div>
          </div>
          <button type="button" class="btn-order" @click="showForm = true">
            Оформить заказ ({{ totalItems }})
          </button>
        </div>
      </aside>
    </div>

    <div class="modal-overlay" v-if="showForm" @click.self="showForm = false">
      <div class="modal">
        <h2>Подтверждение заказа</h2>
        <form @submit.prevent="submitOrder" class="form">
          <label>
            <span>Имя</span>
            <input v-model="form.name" type="text" required placeholder="Ваше имя" />
          </label>
          <label>
            <span>Команда</span>
            <input v-model="form.team" type="text" required placeholder="Название команды" />
          </label>
          <label>
            <span>Телефон</span>
            <input v-model="form.phone" type="tel" required placeholder="+7 999 123-45-67" />
          </label>
          <label>
            <span>Комментарий (необязательно)</span>
            <textarea v-model="form.comment" placeholder="Пожелания к заказу" rows="2" />
          </label>
          <div class="form-actions">
            <button type="button" class="btn-secondary" @click="showForm = false">Отмена</button>
            <button type="submit" class="btn-primary" :disabled="sending">
              {{ sending ? 'Отправка...' : 'Подтвердить заказ' }}
            </button>
          </div>
        </form>
        <p v-if="submitError" class="error">{{ submitError }}</p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'

const categories = ref([])
const products = ref([])
const loading = ref(true)
const selectedCategoryId = ref(null)
const cart = ref(new Map())
const imageFailed = ref(new Set())
const showForm = ref(false)
const sending = ref(false)
const submitError = ref('')

const form = reactive({
  name: '',
  team: '',
  phone: '',
  comment: '',
})

const filteredProducts = computed(() => {
  if (selectedCategoryId.value == null) return products.value
  return products.value.filter((p) => p.category_id === selectedCategoryId.value)
})

const totalItems = computed(() => {
  let n = 0
  cart.value.forEach((q) => (n += q))
  return n
})

const cartEntries = computed(() => Array.from(cart.value.entries()))

function onProductImageError(productId) {
  imageFailed.value.add(productId)
  imageFailed.value = new Set(imageFailed.value)
}

function imageSrc(url) {
  if (!url || typeof url !== 'string') return url
  if (url.startsWith('http')) {
    try {
      const u = new URL(url)
      return u.pathname + u.search
    } catch {
      return url
    }
  }
  return url.startsWith('/') ? url : '/' + url
}

function productById(id) {
  return products.value.find((p) => p.id === id)
}

function productName(id) {
  const p = productById(id)
  return p ? p.name : ''
}

function atLimit(product) {
  const max = product.max_quantity
  if (max == null) return false
  return (cart.value.get(product.id) || 0) >= max
}

function atLimitById(productId) {
  const p = productById(productId)
  if (!p || p.max_quantity == null) return false
  return (cart.value.get(productId) || 0) >= p.max_quantity
}

function addToCart(product) {
  const m = new Map(cart.value)
  const q = (m.get(product.id) || 0) + 1
  const max = product.max_quantity
  if (max != null && q > max) return
  m.set(product.id, q)
  cart.value = m
}

function changeQty(product, delta) {
  const m = new Map(cart.value)
  const q = (m.get(product.id) || 0) + delta
  if (q <= 0) m.delete(product.id)
  else {
    const max = product.max_quantity
    if (max != null && q > max) return
    m.set(product.id, q)
  }
  cart.value = m
}

function changeQtyById(productId, delta) {
  const p = productById(productId)
  if (!p) return
  changeQty(p, delta)
}

async function loadCategories() {
  try {
    const r = await fetch('/api/categories')
    categories.value = await r.json()
  } catch {
    categories.value = []
  }
}

async function loadProducts() {
  loading.value = true
  try {
    const r = await fetch('/api/products')
    products.value = await r.json()
  } finally {
    loading.value = false
  }
}

async function submitOrder() {
  submitError.value = ''
  sending.value = true
  try {
    const items = []
    cart.value.forEach((qty, productId) => {
      items.push({ product_id: productId, quantity: qty })
    })
    const res = await fetch('/api/orders', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        customer_name: form.name,
        team: form.team,
        phone: form.phone,
        items,
        comment: form.comment || null,
      }),
    })
    if (!res.ok) {
      const data = await res.json().catch(() => ({}))
      submitError.value = data.detail || 'Ошибка отправки заказа'
      return
    }
    cart.value = new Map()
    showForm.value = false
    form.name = ''
    form.team = ''
    form.phone = ''
    form.comment = ''
    alert('Заказ отправлен! Мы свяжемся с вами.')
  } finally {
    sending.value = false
  }
}

onMounted(() => {
  loadCategories()
  loadProducts()
})
</script>

<style scoped>
.order-page {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.header {
  padding: 1rem 1.5rem;
  background: var(--bg-card);
  border-bottom: 1px solid var(--border);
  flex-shrink: 0;
}

.back {
  display: inline-block;
  margin-bottom: 0.5rem;
  color: var(--text-muted);
  font-size: 0.9rem;
}

.back:hover {
  color: var(--accent);
}

.page-title {
  font-family: var(--font-title);
  font-size: 1.75rem;
  font-weight: 700;
}

.layout {
  display: grid;
  grid-template-columns: 200px 1fr 260px;
  flex: 1;
  min-height: 0;
}

.sidebar {
  background: var(--bg-card);
  border-right: 1px solid var(--border);
  padding: 1rem;
  overflow-y: auto;
}

.sidebar-cart {
  border-right: none;
  border-left: 1px solid var(--border);
}

.sidebar-title {
  font-size: 0.95rem;
  font-weight: 600;
  color: var(--text-muted);
  margin-bottom: 0.75rem;
}

.categories-list {
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
}

.category-btn {
  text-align: left;
  padding: 0.5rem 0.75rem;
  border-radius: 8px;
  background: transparent;
  color: var(--text);
  font-size: 0.9rem;
  border: none;
  cursor: pointer;
}

.category-btn:hover {
  background: rgba(124, 179, 66, 0.15);
}

.category-btn.active {
  background: var(--accent);
  color: #fff;
  font-weight: 600;
}

.main {
  padding: 1rem;
  overflow-y: auto;
}

.products-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 1.25rem;
  align-items: stretch;
}

.product-card {
  display: flex;
  flex-direction: column;
  min-height: 0;
  background: var(--bg-card);
  border-radius: var(--radius);
  overflow: hidden;
  border: 1px solid var(--border);
  transition: transform 0.2s, box-shadow 0.2s;
}

.product-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow);
}

.product-image-wrap {
  flex: 1;
  min-height: 0;
  width: 100%;
  background: rgba(0, 0, 0, 0.15);
}

.product-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.product-image-placeholder {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  height: 100%;
  background: rgba(124, 179, 66, 0.2);
}

.placeholder-letter {
  font-size: 2.5rem;
  font-weight: 700;
  color: var(--accent);
  text-transform: uppercase;
}

.product-info {
  flex-shrink: 0;
  padding: 0.75rem;
}

.product-name {
  font-size: 0.95rem;
  font-weight: 600;
  margin-bottom: 0.2rem;
}

.product-price {
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-bottom: 0.2rem;
}

.product-limit {
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-bottom: 0.4rem;
}

.quantity {
  display: flex;
  align-items: center;
  gap: 0.35rem;
}

.qty-btn {
  width: 28px;
  height: 28px;
  border-radius: 6px;
  background: var(--accent);
  color: #fff;
  font-weight: 600;
  font-size: 1rem;
  border: none;
  cursor: pointer;
}

.qty-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.qty-btn.small {
  width: 24px;
  height: 24px;
  font-size: 0.9rem;
}

.qty-num {
  min-width: 1.25rem;
  text-align: center;
  font-size: 0.9rem;
}

.add-btn {
  padding: 0.4rem 0.75rem;
  border-radius: 6px;
  background: var(--accent);
  color: #fff;
  font-weight: 600;
  font-size: 0.85rem;
  border: none;
  cursor: pointer;
  width: 100%;
}

.add-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.loading, .empty {
  text-align: center;
  padding: 2rem;
  color: var(--text-muted);
}

.cart-empty {
  text-align: center;
  padding: 1.5rem 0;
  color: var(--text-muted);
  font-size: 0.9rem;
}

.cart-empty-image {
  max-width: 100%;
  height: auto;
  display: block;
  margin: 0 auto 0.75rem;
}

.cart-empty-hint {
  font-size: 0.8rem;
  margin-top: 0.25rem;
}

.cart-list {
  display: flex;
  flex-direction: column;
  gap: 0.5rem;
}

.cart-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 0.5rem 0;
  border-bottom: 1px solid var(--border);
  font-size: 0.9rem;
}

.cart-item-name {
  flex: 1;
  min-width: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  padding-right: 0.5rem;
}

.cart-item-qty {
  display: flex;
  align-items: center;
  gap: 0.25rem;
}

.cart-item-qty span {
  min-width: 1.25rem;
  text-align: center;
}

.btn-order {
  margin-top: 1rem;
  width: 100%;
  padding: 0.75rem;
  font-size: 1rem;
  font-weight: 600;
  color: #fff;
  background: var(--accent);
  border-radius: var(--radius);
  border: none;
  cursor: pointer;
}

.btn-order:hover {
  background: var(--accent-hover);
}

.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.7);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;
  padding: 1rem;
}

.modal {
  background: var(--bg-card);
  border-radius: var(--radius);
  padding: 1.5rem;
  max-width: 400px;
  width: 100%;
  border: 1px solid var(--border);
}

.modal h2 {
  font-family: var(--font-title);
  font-size: 1.25rem;
  margin-bottom: 1rem;
}

.form label {
  display: block;
  margin-bottom: 1rem;
}

.form label span {
  display: block;
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-bottom: 0.25rem;
}

.form input,
.form textarea {
  width: 100%;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-dark);
  color: var(--text);
}

.form-actions {
  display: flex;
  gap: 0.75rem;
  margin-top: 1rem;
}

.btn-secondary {
  padding: 0.6rem 1rem;
  border-radius: 8px;
  background: transparent;
  color: var(--text-muted);
  border: 1px solid var(--border);
  cursor: pointer;
}

.btn-primary {
  flex: 1;
  padding: 0.6rem 1rem;
  border-radius: 8px;
  background: var(--accent);
  color: #fff;
  font-weight: 600;
  border: none;
  cursor: pointer;
}

.btn-primary:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.error {
  margin-top: 0.75rem;
  color: #ef5350;
  font-size: 0.9rem;
}

@media (max-width: 768px) {
  .layout {
    grid-template-columns: 1fr;
    grid-template-rows: auto 1fr auto;
  }

  .sidebar-categories {
    border-right: none;
    border-bottom: 1px solid var(--border);
    display: flex;
    flex-direction: row;
    flex-wrap: wrap;
    gap: 0.5rem;
    align-items: center;
  }

  .sidebar-title {
    margin-bottom: 0;
    margin-right: 0.5rem;
  }

  .categories-list {
    flex-direction: row;
    flex-wrap: wrap;
  }

  .sidebar-cart {
    border-left: none;
    border-top: 1px solid var(--border);
  }
}
</style>
