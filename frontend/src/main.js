import { createApp } from 'vue'
import './style.css'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css' // 一定要引入样式！
import App from './App.vue'

createApp(App).use(ElementPlus).mount('#app')
