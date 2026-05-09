import { ref, onMounted, onUnmounted } from 'vue'
export function useWebSocket(url: string) {
  const ws = ref<WebSocket|null>(null)
  const messages = ref<any[]>([])
  const connected = ref(false)
  function connect() {
    ws.value = new WebSocket(url)
    ws.value.onopen = () => { connected.value = true }
    ws.value.onmessage = (e) => { messages.value.push(JSON.parse(e.data)); if(messages.value.length>500) messages.value.shift() }
    ws.value.onclose = () => { connected.value = false; setTimeout(connect, 3000) }
  }
  function send(data: any) { if(ws.value?.readyState===WebSocket.OPEN) ws.value.send(JSON.stringify(data)) }
  onMounted(connect)
  onUnmounted(() => ws.value?.close())
  return { messages, connected, send }
}
