<template>
  <div class="admin-page">
    <header class="header">
      <router-link to="/" class="back">← На главную</router-link>
      <h1 class="page-title">Админка</h1>
    </header>

    <section class="section">
      <h2>Картинки главной страницы</h2>
      <p class="hint">Загрузите файл или вставьте ссылку. Для телефона можно задать отдельную картинку.</p>
      <div class="landing-form">
        <label>
          <span>Ноутбук (широкий экран)</span>
          <div class="input-row">
            <input
              type="file"
              accept="image/*"
              @change="onFile($event, 'desktop')"
              class="file-input"
            />
            <input v-model="landing.desktop" type="text" placeholder="URL или загрузите файл" />
          </div>
        </label>
        <label>
          <span>Телефон (узкий экран)</span>
          <div class="input-row">
            <input
              type="file"
              accept="image/*"
              @change="onFile($event, 'mobile')"
              class="file-input"
            />
            <input v-model="landing.mobile" type="text" placeholder="URL или загрузите файл" />
          </div>
        </label>
        <button type="button" class="btn-submit" @click="saveLanding" :disabled="landingSaving">
          {{ landingSaving ? 'Сохранение...' : 'Сохранить картинки' }}
        </button>
      </div>
      <p v-if="landingMessage" class="message" :class="{ error: landingError }">{{ landingMessage }}</p>
    </section>

    <section class="section">
      <h2>Категории</h2>
      <p class="hint">Создайте категории, затем при добавлении товара выберите категорию и лимит количества.</p>
      <div class="category-add">
        <input v-model="newCategoryName" type="text" placeholder="Название категории" />
        <button type="button" class="btn-submit" @click="addCategory" :disabled="!newCategoryName.trim() || categorySending">
          {{ categorySending ? '...' : 'Добавить категорию' }}
        </button>
      </div>
      <ul v-if="categories.length" class="categories-list">
        <li v-for="c in categories" :key="c.id">{{ c.name }}</li>
      </ul>
    </section>

    <section class="section">
      <h2>Добавить товар</h2>
    <form @submit.prevent="addProduct" class="form">
      <label>
        <span>Название товара</span>
        <input v-model="form.name" type="text" required placeholder="Например: Яйца" />
      </label>
      <label>
        <span>Категория</span>
        <select v-model="form.category_id" class="select">
          <option :value="null">— без категории —</option>
          <option v-for="c in categories" :key="c.id" :value="c.id">{{ c.name }}</option>
        </select>
      </label>
      <label>
        <span>Картинка товара</span>
        <div class="input-row">
          <input
            type="file"
            accept="image/*"
            @change="onProductImage($event)"
            class="file-input"
          />
          <input v-model="form.image_url" type="text" placeholder="/uploads/... или ссылка" />
        </div>
      </label>
      <label>
        <span>Цена (₽)</span>
        <input v-model.number="form.price" type="number" step="0.01" min="0" placeholder="0" />
      </label>
      <label>
        <span>Лимит на команду (шт.) — необязательно</span>
        <input v-model.number="form.max_quantity" type="number" min="0" placeholder="например 2" />
      </label>
      <button type="submit" class="btn-submit" :disabled="sending">
        {{ sending ? 'Добавляем...' : 'Добавить товар' }}
      </button>
    </form>

    <p v-if="message" class="message" :class="{ error: messageError }">{{ message }}</p>
    </section>

    <section class="products-list" v-if="products.length">
      <h2>Текущие товары</h2>
      <ul>
        <li v-for="p in products" :key="p.id">
          <span>{{ p.name }}</span>
          <span v-if="p.price > 0">{{ p.price }} ₽</span>
        </li>
      </ul>
    </section>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'

const form = reactive({
  name: '',
  image_url: '',
  price: 0,
  category_id: null,
  max_quantity: null,
})
const sending = ref(false)
const message = ref('')
const messageError = ref(false)
const products = ref([])
const categories = ref([])
const newCategoryName = ref('')
const categorySending = ref(false)

const landing = reactive({ desktop: '', mobile: '' })
const landingSaving = ref(false)
const landingMessage = ref('')
const landingError = ref(false)

async function loadLanding() {
  try {
    const r = await fetch('/api/admin/settings/landing')
    const data = await r.json()
    landing.desktop = data.desktopImage || ''
    landing.mobile = data.mobileImage || ''
  } catch {
    //
  }
}

async function onFile(event, type) {
  const file = event.target.files?.[0]
  if (!file) return
  const fd = new FormData()
  fd.append('file', file)
  try {
    const r = await fetch('/api/admin/upload', { method: 'POST', body: fd })
    const data = await r.json()
    if (data.url) {
      if (type === 'desktop') landing.desktop = data.url
      else landing.mobile = data.url
    }
  } catch {
    landingMessage.value = 'Ошибка загрузки файла'
    landingError.value = true
  }
  event.target.value = ''
}

async function onProductImage(event) {
  const file = event.target.files?.[0]
  if (!file) return
  const fd = new FormData()
  fd.append('file', file)
  try {
    const r = await fetch('/api/admin/upload', { method: 'POST', body: fd })
    const data = await r.json()
    if (data.url) form.image_url = data.url
  } catch {
    message.value = 'Ошибка загрузки картинки'
    messageError.value = true
  }
  event.target.value = ''
}

async function saveLanding() {
  landingSaving.value = true
  landingMessage.value = ''
  landingError.value = false
  try {
    const res = await fetch('/api/admin/settings/landing', {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        desktop_image: landing.desktop || null,
        mobile_image: landing.mobile || null,
      }),
    })
    if (!res.ok) throw new Error('Ошибка сохранения')
    landingMessage.value = 'Картинки сохранены'
  } catch {
    landingMessage.value = 'Ошибка сохранения'
    landingError.value = true
  } finally {
    landingSaving.value = false
  }
}

async function loadCategories() {
  try {
    const r = await fetch('/api/categories')
    categories.value = await r.json()
  } catch {
    categories.value = []
  }
}

async function addCategory() {
  const name = newCategoryName.value.trim()
  if (!name) return
  categorySending.value = true
  try {
    const res = await fetch('/api/categories', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ name, sort_order: categories.value.length }),
    })
    if (!res.ok) throw new Error()
    newCategoryName.value = ''
    await loadCategories()
  } catch {
    //
  } finally {
    categorySending.value = false
  }
}

async function loadProducts() {
  try {
    const r = await fetch('/api/products')
    products.value = await r.json()
  } catch {
    products.value = []
  }
}

async function addProduct() {
  sending.value = true
  message.value = ''
  messageError.value = false
  try {
    const res = await fetch('/api/admin/products', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        name: form.name,
        image_url: form.image_url || null,
        price: form.price || 0,
        category_id: form.category_id || null,
        max_quantity: form.max_quantity || null,
      }),
    })
    if (!res.ok) {
      const data = await res.json().catch(() => ({}))
      message.value = data.detail || 'Ошибка добавления'
      messageError.value = true
      return
    }
    message.value = 'Товар добавлен'
    form.name = ''
    form.image_url = ''
    form.price = 0
    form.category_id = null
    form.max_quantity = null
    await loadProducts()
  } finally {
    sending.value = false
  }
}

onMounted(() => {
  loadCategories()
  loadProducts()
  loadLanding()
})
</script>

<style scoped>
.admin-page {
  min-height: 100vh;
  padding: 1.5rem;
  max-width: 500px;
  margin: 0 auto;
}

.header {
  margin-bottom: 1.5rem;
}

.back {
  display: inline-block;
  margin-bottom: 0.5rem;
  color: var(--text-muted);
  font-size: 0.9rem;
}

.page-title {
  font-family: var(--font-title);
  font-size: 1.5rem;
}

.section {
  margin-bottom: 2rem;
}

.section h2 {
  font-size: 1.1rem;
  color: var(--text-muted);
  margin-bottom: 0.5rem;
}

.hint {
  font-size: 0.85rem;
  color: var(--text-muted);
  margin-bottom: 1rem;
}

.landing-form label {
  display: block;
  margin-bottom: 1rem;
}

.landing-form .input-row {
  display: flex;
  gap: 0.5rem;
  align-items: center;
}

.landing-form .input-row input[type="text"] {
  flex: 1;
}

.file-input {
  max-width: 140px;
  font-size: 0.8rem;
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

.form input {
  width: 100%;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text);
}

.btn-submit {
  margin-top: 0.5rem;
  padding: 0.75rem 1.5rem;
  font-size: 1rem;
  font-weight: 600;
  color: #fff;
  background: var(--accent);
  border-radius: 8px;
}

.btn-submit:disabled {
  opacity: 0.7;
  cursor: not-allowed;
}

.message {
  margin-top: 1rem;
  color: var(--accent);
}

.message.error {
  color: #ef5350;
}

.products-list {
  margin-top: 2rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--border);
}

.products-list h2 {
  font-size: 1rem;
  color: var(--text-muted);
  margin-bottom: 0.75rem;
}

.products-list ul {
  list-style: none;
}

.products-list li {
  display: flex;
  justify-content: space-between;
  padding: 0.5rem 0;
  border-bottom: 1px solid var(--border);
}

.category-add {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 0.75rem;
}

.category-add input {
  flex: 1;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text);
}

.categories-list {
  list-style: none;
  font-size: 0.9rem;
  color: var(--text-muted);
}

.categories-list li {
  padding: 0.25rem 0;
}

.select {
  width: 100%;
  padding: 0.6rem 0.75rem;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--bg-card);
  color: var(--text);
}
</style>
