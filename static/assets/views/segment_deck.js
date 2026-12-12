window.WalsegSegmentDeck = {
  name: "WalsegSegmentDeck",
  props: {
    volumes: Array,
    segments: Array,
    selectedVol: String,
    // 齐套口径完全由后端下发，组件只渲染不重算（三处同源）。
    completenessGreen: Boolean,
    completenessReason: String,
    board: Object,
  },
  emits: ["select-vol"],
  computed: {
    formalSegments() {
      // 正式侧只列 formal 段；任何 mixed/draft 都不允许混进正式列表。
      return (this.segments || []).filter((s) => s.formal_status === "formal");
    },
    blockedSegments() {
      return (this.segments || []).filter((s) => s.formal_status !== "formal");
    },
  },
  template: `
  <section class="panel">
    <h2>段卷与段文件 · 分账视图</h2>
    <p class="muted">512 字节页为最小寻址单位；正式段与隔离廊严格分册，甲路径硬拒不留草稿。</p>
    <div class="form-row">
      <label>段卷
        <select :value="selectedVol" @change="$emit('select-vol', $event.target.value)">
          <option v-for="v in volumes" :key="v.vol_key" :value="v.vol_key">{{ v.vol_key }} · 分片 {{ v.shard_id }}</option>
        </select>
      </label>
      <span class="light-cell">
        分列齐套灯：
        <span :class="completenessGreen ? 'light light-green' : 'light light-red'">
          {{ completenessGreen ? '齐套绿' : '齐套灭' }}
        </span>
        <span class="muted" style="margin-left:8px">{{ completenessReason }}</span>
      </span>
    </div>

    <div class="grid-two">
      <div>
        <h3 class="muted">正式段卷列表（formal 专册）</h3>
        <table v-if="formalSegments.length">
          <thead><tr><th>段号</th><th>epoch</th><th>页数</th><th>字节</th><th>状态</th><th>路径标签</th></tr></thead>
          <tbody>
            <tr v-for="s in formalSegments" :key="s.seg_no">
              <td>{{ s.seg_no }}</td><td>{{ s.epoch }}</td><td>{{ s.page_count }}</td>
              <td>{{ s.byte_size }}</td><td class="tag-ok">{{ s.formal_status }}</td><td>{{ s.path_label }}</td>
            </tr>
          </tbody>
        </table>
        <p v-else class="muted">正式册暂无段文件。</p>
        <p class="muted" v-if="board">正式册页账：{{ board.formal_ledger_pages }} 页 · used_pages {{ board.used_pages }}/{{ board.quota_pages }}</p>
      </div>
      <div>
        <h3 class="muted">隔离/混收拦截栏（不入正式册）</h3>
        <table v-if="blockedSegments.length">
          <thead><tr><th>段号</th><th>状态</th><th>页数</th><th>路径标签</th></tr></thead>
          <tbody>
            <tr v-for="s in blockedSegments" :key="s.seg_no">
              <td>{{ s.seg_no }}</td><td class="tag-bad">{{ s.formal_status }}</td><td>{{ s.page_count }}</td><td>{{ s.path_label }}</td>
            </tr>
          </tbody>
        </table>
        <p v-else class="muted">甲路径下混列流当场硬拒，不产生 mixed/draft 草稿段；坏页仅入隔离廊台账。</p>
        <p class="muted" v-if="board">隔离廊挂账：{{ board.quarantine_ledger_rows }} 行（待值班核清，灯保持熄灭）。</p>
      </div>
    </div>
    <p class="muted">混列坏页与正式页严禁两边掺用；隔离廊未清空、正式册存在非正式态段时，齐套灯一律灭。</p>
  </section>`
};
