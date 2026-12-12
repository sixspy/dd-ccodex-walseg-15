window.WalsegDecodeBench = {
  name: "WalsegDecodeBench",
  props: { faults: Array },
  data() { return { pages: [], completeness: null, busy: false }; },
  methods: {
    ownerLabel(p) {
      if (!p.ok) return "已硬拒";
      return p.owner === "quarantine" ? "隔离卷" : "正式卷";
    },
    async preview() {
      const file = this.$refs.sample.files[0];
      if (!file) return;
      const fd = new FormData(); fd.append("file", file);
      this.busy = true;
      try {
        const res = await fetch("/api/decode/preview", { method: "POST", body: fd, credentials: "include" });
        const data = await res.json();
        this.pages = data.pages || [];
        this.completeness = data.completeness || null;
      } finally { this.busy = false; }
    }
  },
  template: `
  <section class="panel">
    <h2>解码预览与页型故障表</h2>
    <div class="form-row">
      <label>样本页文件<input type="file" ref="sample"/></label>
      <button class="btn" :disabled="busy" @click="preview">扫页预览</button>
      <span class="light-cell" v-if="completeness">
        流级齐套灯：
        <span :class="completeness.completeness_green ? 'light light-green' : 'light light-red'">
          {{ completeness.completeness_green ? '齐套绿' : '齐套灭' }}
        </span>
        <span class="muted" style="margin-left:8px">
          正式可读 {{ completeness.formal_readable_pages }} / 硬拒 {{ completeness.rejected_pages }} / 共 {{ completeness.total_pages }}
        </span>
      </span>
    </div>
    <div class="grid-two">
      <div>
        <h3 class="muted">扫页结果（按归属分列）</h3>
        <table v-if="pages.length" class="mix-table">
          <thead><tr><th>页序</th><th>判定</th><th>卷属</th><th>正式可读</th><th>详情</th></tr></thead>
          <tbody>
            <tr v-for="p in pages" :key="p.index">
              <td>#{{ p.index }}</td>
              <td><span :class="p.ok ? 'tag-ok' : 'tag-bad'">{{ p.ok ? '通过' : '硬拒' }}</span></td>
              <td>{{ ownerLabel(p) }}</td>
              <td>
                <span :class="p.formal_readable ? 'tag-ok' : 'tag-bad'">
                  {{ p.formal_readable ? '可读' : '禁读' }}
                </span>
              </td>
              <td class="muted">
                <span v-if="p.ok">LSN {{ p.lsn }} · 记录 {{ p.records.length }}</span>
                <span v-else class="mix-code">{{ p.error_code }}</span>
              </td>
            </tr>
          </tbody>
        </table>
        <p v-else class="muted">尚未投喂样本。</p>
      </div>
      <div>
        <h3 class="muted">登记故障</h3>
        <div class="fault-grid">
          <div v-for="f in faults" :key="f.slug" class="fault-card">
            <strong>{{ f.cut_id }}. {{ f.title }}</strong><br/>
            <span class="muted">页型 0x{{ f.page_type.toString(16) }} · {{ f.wired ? '已接' : '空桩' }}</span>
          </div>
        </div>
      </div>
    </div>
    <p class="muted">扫页预览不上账，仅供值班对照 TLV 偏移与错误码；归属错译/串卷页 formal_readable 恒为禁读。</p>
    <p class="muted">页型故障表通过页型登记表发现，与文件名扫描机制不同。</p>
  </section>`
};
