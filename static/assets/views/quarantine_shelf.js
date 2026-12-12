window.WalsegQuarantineShelf = {
  name: "WalsegQuarantineShelf",
  props: { items: Array, volKey: String },
  methods: {
    fmtHex(row) {
      return window.WalsegFormat
        ? window.WalsegFormat.shortenHex(row.raw_hex, 12)
        : (row.raw_hex || "").slice(0, 24);
    },
    isMix(code) {
      return code === "MIX_OWNER_CONFLICT" || code === "MIX_CROSS_VOLUME";
    },
  },
  template: `
  <section class="panel">
    <h2>隔离廊 · {{ volKey }}（独立台账）</h2>
    <p class="muted">畸形页不入正式段，仅保留错误码与原始十六进制片段；归属错译/串卷页在此分账，齐套灯随之熄灭。</p>
    <table v-if="items.length">
      <thead><tr><th>页序</th><th>错误码</th><th>时间</th><th>片段</th></tr></thead>
      <tbody>
        <tr v-for="row in items" :key="row.id">
          <td>{{ row.page_index }}</td>
          <td :class="isMix(row.error_code) ? 'tag-bad mix-code' : 'tag-bad'">{{ row.error_code }}</td>
          <td>{{ row.created_at }}</td>
          <td><code>{{ fmtHex(row) }}</code></td>
        </tr>
      </tbody>
    </table>
    <p v-else class="muted">当前卷暂无隔离行。</p>
  </section>`,
};
