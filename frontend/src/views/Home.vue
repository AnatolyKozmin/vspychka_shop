<template>
  <div class="landing">
    <div class="hero">
      <picture class="hero-picture">
        <source media="(max-width: 768px)" :srcset="forestMobile" />
        <img
          class="hero-image"
          :src="forestDesktop"
          alt="Лес"
          @error="onImageError"
        />
      </picture>
      <div class="hero-overlay" />
      <h1 class="title">Вспышка</h1>
      <router-link to="/order" class="cta">Перейти к заказу</router-link>
      <p class="credits">Photo made by Толя Денисов · Site made by Толя Козьмин</p>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const PLACEHOLDER =
  'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=1920&q=80'
const forestDesktop = ref('/forest.jpeg')
const forestMobile = ref('/forest-mobile.jpeg')

function toSameOriginUrl(url) {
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

onMounted(async () => {
  try {
    const r = await fetch('/api/settings/landing')
    const data = await r.json()
    if (data.desktopImage) forestDesktop.value = toSameOriginUrl(data.desktopImage)
    if (data.mobileImage) forestMobile.value = toSameOriginUrl(data.mobileImage)
  } catch {
    // оставляем дефолты
  }
})

function onImageError(e) {
  const img = e.target
  if (img.dataset.fallback) return
  img.dataset.fallback = '1'
  img.src = PLACEHOLDER
}
</script>

<style scoped>
.landing {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
}

.hero {
  position: relative;
  width: 100%;
  min-height: 100vh;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  overflow: hidden;
}

.hero-picture {
  position: absolute;
  inset: 0;
  z-index: 0;
  background: var(--bg-dark);
}

.hero-picture img {
  min-height: 100%;
}

.hero-image {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.hero-overlay {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    to bottom,
    rgba(0, 0, 0, 0.25) 0%,
    rgba(0, 0, 0, 0.4) 50%,
    rgba(0, 0, 0, 0.6) 100%
  );
  z-index: 1;
}

.title {
  position: relative;
  z-index: 2;
  font-family: var(--font-title);
  font-size: clamp(3rem, 10vw, 6rem);
  font-weight: 800;
  color: #fff;
  text-shadow:
    0 0 30px rgba(0, 0, 0, 0.5),
    0 2px 12px rgba(0, 0, 0, 0.4);
  letter-spacing: 0.02em;
  margin-bottom: 2rem;
}

.cta {
  position: relative;
  z-index: 2;
  display: inline-block;
  padding: 1rem 2.5rem;
  font-size: 1.25rem;
  font-weight: 600;
  color: #fff;
  background: var(--accent);
  border-radius: 999px;
  box-shadow: var(--shadow);
  transition: background 0.2s, transform 0.2s;
}

.cta:hover {
  background: var(--accent-hover);
  transform: scale(1.03);
}

.credits {
  position: absolute;
  bottom: 0.5rem;
  left: 0;
  right: 0;
  z-index: 2;
  margin: 0;
  font-size: 0.6rem;
  color: rgba(255, 255, 255, 0.4);
  text-align: center;
  font-weight: 400;
  letter-spacing: 0.02em;
}
</style>
