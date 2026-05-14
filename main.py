import streamlit as st
import hashlib
from database import init_db, insert_item, get_all_items, get_items_by_time, delete_item, update_item, get_item_by_id, update_sort_order
from utils import CATEGORIES, TIME_OPTIONS, check_compatibility, generate_recommendations

# ─── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="My Skin Routine",
    page_icon="🌸",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Init DB ───────────────────────────────────────────────────────────────────
init_db()

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Sans+JP:wght@300;400;500;700&family=Playfair+Display:ital,wght@0,400;0,700;1,400&display=swap');

/* Base */
html, body, [class*="css"] {
    font-family: 'Noto Sans JP', sans-serif;
}

/* Hide default streamlit elements */
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

/* Background */
.stApp {
    background: linear-gradient(135deg, #fdf6f0 0%, #fce4ec 50%, #f3e5f5 100%);
    min-height: 100vh;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #fff8f5 0%, #fce4ec 100%);
    border-right: 1px solid #f8bbd0;
}
[data-testid="stSidebar"] .block-container {
    padding-top: 2rem;
}

/* Page title */
.page-title {
    font-family: 'Playfair Display', serif;
    font-size: 2.2rem;
    font-weight: 700;
    color: #ad1457;
    margin-bottom: 0.2rem;
    line-height: 1.2;
}
.page-subtitle {
    font-size: 0.9rem;
    color: #c06090;
    margin-bottom: 1.8rem;
    font-weight: 300;
    letter-spacing: 0.05em;
}

/* Cards */
.item-card {
    background: rgba(255,255,255,0.85);
    backdrop-filter: blur(8px);
    border-radius: 16px;
    padding: 1.2rem 1.4rem;
    margin-bottom: 1rem;
    border: 1px solid rgba(248,187,208,0.5);
    box-shadow: 0 2px 12px rgba(173,20,87,0.07);
    transition: box-shadow 0.2s;
}
.item-card:hover {
    box-shadow: 0 6px 24px rgba(173,20,87,0.13);
}
.item-card-header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 0.6rem;
}
.item-card-title {
    font-size: 1.05rem;
    font-weight: 700;
    color: #880e4f;
}
.item-card-brand {
    font-size: 0.82rem;
    color: #c06090;
    font-weight: 400;
    margin-top: 0.1rem;
}
.item-card-category {
    font-size: 0.75rem;
    color: #9c6080;
    background: #fce4ec;
    border-radius: 20px;
    padding: 0.18rem 0.7rem;
    display: inline-block;
    margin-bottom: 0.5rem;
}
.item-card-time {
    font-size: 0.78rem;
    font-weight: 600;
    padding: 0.2rem 0.7rem;
    border-radius: 20px;
    display: inline-block;
    margin-left: 0.4rem;
}
.time-morning { background: #fff3e0; color: #e65100; }
.time-evening { background: #e8eaf6; color: #283593; }
.time-both    { background: #e8f5e9; color: #1b5e20; }

.item-card-ingredients {
    font-size: 0.78rem;
    color: #9e9e9e;
    margin-top: 0.4rem;
}
.item-card-memo {
    font-size: 0.82rem;
    color: #757575;
    margin-top: 0.35rem;
    font-style: italic;
}

/* Conflict cards */
.conflict-danger {
    background: rgba(255,235,238,0.9);
    border: 1px solid #ffcdd2;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.conflict-caution {
    background: rgba(255,253,231,0.9);
    border: 1px solid #fff9c4;
    border-radius: 12px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}
.conflict-title { font-weight: 700; font-size: 0.95rem; margin-bottom: 0.3rem; }
.conflict-danger .conflict-title { color: #b71c1c; }
.conflict-caution .conflict-title { color: #f57f17; }
.conflict-items { font-size: 0.82rem; color: #616161; margin-bottom: 0.3rem; }
.conflict-reason { font-size: 0.85rem; color: #424242; }

/* Rec cards */
.rec-card {
    background: rgba(255,255,255,0.85);
    border: 1px solid rgba(206,147,216,0.4);
    border-radius: 14px;
    padding: 1.1rem 1.3rem;
    margin-bottom: 0.85rem;
    box-shadow: 0 2px 8px rgba(156,39,176,0.07);
}
.rec-title { font-weight: 700; font-size: 0.98rem; color: #6a1b9a; margin-bottom: 0.3rem; }
.rec-detail { font-size: 0.84rem; color: #555; margin-bottom: 0.4rem; }
.rec-suggestions { font-size: 0.8rem; color: #888; }

/* Section header */
.section-header {
    font-family: 'Playfair Display', serif;
    font-size: 1.25rem;
    color: #ad1457;
    font-weight: 700;
    margin: 1.2rem 0 0.8rem 0;
    padding-bottom: 0.3rem;
    border-bottom: 2px solid #f8bbd0;
}

/* Sidebar logo */
.sidebar-logo {
    font-family: 'Playfair Display', serif;
    font-size: 1.5rem;
    color: #ad1457;
    font-weight: 700;
    text-align: center;
    padding: 0.5rem 0 1.5rem 0;
    letter-spacing: 0.03em;
}
.sidebar-logo span { font-style: italic; }

/* Empty state */
.empty-state {
    text-align: center;
    color: #c9a0b0;
    padding: 3rem 1rem;
    font-size: 1rem;
}
.empty-icon { font-size: 3rem; margin-bottom: 0.5rem; }

/* Login */
.login-wrapper {
    max-width: 380px;
    margin: 6vh auto 0 auto;
    background: rgba(255,255,255,0.9);
    border-radius: 24px;
    padding: 2.5rem 2rem;
    box-shadow: 0 8px 40px rgba(173,20,87,0.12);
    text-align: center;
}
.login-logo {
    font-family: 'Playfair Display', serif;
    font-size: 2rem;
    color: #ad1457;
    font-weight: 700;
    margin-bottom: 0.2rem;
}
.login-sub { font-size: 0.85rem; color: #c06090; margin-bottom: 1.8rem; }

/* Stats strip */
.stats-strip {
    display: flex;
    gap: 1rem;
    margin-bottom: 1.5rem;
    flex-wrap: wrap;
}
.stat-box {
    flex: 1;
    min-width: 100px;
    background: rgba(255,255,255,0.8);
    border-radius: 12px;
    padding: 0.9rem 1rem;
    text-align: center;
    border: 1px solid rgba(248,187,208,0.5);
    box-shadow: 0 2px 8px rgba(173,20,87,0.06);
}
.stat-number {
    font-family: 'Playfair Display', serif;
    font-size: 2rem;
    font-weight: 700;
    color: #ad1457;
    line-height: 1;
}
.stat-label {
    font-size: 0.75rem;
    color: #c06090;
    margin-top: 0.2rem;
}

/* Routine step */
.step-badge {
    display: inline-block;
    width: 28px;
    height: 28px;
    border-radius: 50%;
    background: linear-gradient(135deg, #f48fb1, #ad1457);
    color: white;
    font-weight: 700;
    font-size: 0.85rem;
    line-height: 28px;
    text-align: center;
    margin-right: 0.5rem;
    flex-shrink: 0;
}
</style>
""", unsafe_allow_html=True)

# ─── Auth ─────────────────────────────────────────────────────────────────────
PASSWORD_HASH = hashlib.sha256("skincare2024".encode()).hexdigest()

def check_password(pw: str) -> bool:
    return hashlib.sha256(pw.encode()).hexdigest() == PASSWORD_HASH

def login_page():
    st.markdown("""
    <div class="login-wrapper">
        <div class="login-logo">🌸 My Skin Routine</div>
        <div class="login-sub">あなただけのスキンケア記録帳</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        pw = st.text_input("パスワード", type="password", placeholder="パスワードを入力", key="login_pw")
        if st.button("ログイン", use_container_width=True, type="primary"):
            if check_password(pw):
                st.session_state["authenticated"] = True
                st.rerun()
            else:
                st.error("パスワードが違います")
        st.caption("デフォルトパスワード：**skincare2024**")

# ─── Session state ─────────────────────────────────────────────────────────────
if "authenticated" not in st.session_state:
    st.session_state["authenticated"] = False
if "page" not in st.session_state:
    st.session_state["page"] = "ホーム"
if "edit_id" not in st.session_state:
    st.session_state["edit_id"] = None

if not st.session_state["authenticated"]:
    login_page()
    st.stop()

# ─── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-logo">🌸 <span>My Skin</span><br>Routine</div>', unsafe_allow_html=True)

    pages = {
        "🏠 ホーム": "ホーム",
        "➕ アイテム登録": "登録",
        "☀️ 朝ルーティン": "朝",
        "🌙 夜ルーティン": "夜",
        "🔬 相性診断": "診断",
        "💡 レコメンド": "レコメンド",
    }
    for label, key in pages.items():
        active = st.session_state["page"] == key
        if st.button(label, use_container_width=True, type="primary" if active else "secondary"):
            st.session_state["page"] = key
            st.session_state["edit_id"] = None
            st.rerun()

    st.divider()
    if st.button("🚪 ログアウト", use_container_width=True):
        st.session_state["authenticated"] = False
        st.rerun()

# ─── Helper: render item card ─────────────────────────────────────────────────
def render_item_card(item, show_actions=True, step_num=None):
    time_class = {"朝": "time-morning", "夜": "time-evening", "両方": "time-both"}.get(item["time_of_use"], "time-both")
    ings_str = "、".join(item["ingredients"]) if item["ingredients"] else "—"
    step_html = f'<div class="step-badge">{step_num}</div>' if step_num else ""

    st.markdown(f"""
    <div class="item-card">
        <div class="item-card-header">
            <div>
                <div style="display:flex;align-items:center;">{step_html}<span class="item-card-title">{item['product_name']}</span></div>
                <div class="item-card-brand">🏷️ {item['brand']}</div>
            </div>
            <div>
                <span class="item-card-time {time_class}">{item['time_of_use']}</span>
            </div>
        </div>
        <div class="item-card-category">📂 {item['category']} › {item['subcategory']}</div>
        <div class="item-card-ingredients">🧪 {ings_str}</div>
        {"<div class='item-card-memo'>📝 " + item['memo'] + "</div>" if item['memo'] else ""}
    </div>
    """, unsafe_allow_html=True)

    if show_actions:
        col1, col2 = st.columns([1, 1])
        with col1:
            if st.button("✏️ 編集", key=f"edit_{item['id']}"):
                st.session_state["edit_id"] = item["id"]
                st.session_state["page"] = "登録"
                st.rerun()
        with col2:
            if st.button("🗑️ 削除", key=f"del_{item['id']}"):
                delete_item(item["id"])
                st.rerun()

# ─── Pages ────────────────────────────────────────────────────────────────────
page = st.session_state["page"]

# ── ホーム ────────────────────────────────────────────────────────────────────
if page == "ホーム":
    st.markdown('<div class="page-title">🌸 My Skin Routine</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">あなたのスキンケアをスマートに管理</div>', unsafe_allow_html=True)

    items = get_all_items()
    morning = [i for i in items if i["time_of_use"] in ["朝", "両方"]]
    evening = [i for i in items if i["time_of_use"] in ["夜", "両方"]]
    conflicts = check_compatibility(items)
    danger_count = sum(1 for c in conflicts if c["severity"] == "danger")

    st.markdown(f"""
    <div class="stats-strip">
        <div class="stat-box"><div class="stat-number">{len(items)}</div><div class="stat-label">総アイテム数</div></div>
        <div class="stat-box"><div class="stat-number">{len(morning)}</div><div class="stat-label">☀️ 朝用</div></div>
        <div class="stat-box"><div class="stat-number">{len(evening)}</div><div class="stat-label">🌙 夜用</div></div>
        <div class="stat-box"><div class="stat-number">{danger_count}</div><div class="stat-label">⚠️ 要注意</div></div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="section-header">☀️ 今日の朝ルーティン</div>', unsafe_allow_html=True)
        if morning:
            for i, item in enumerate(morning[:4]):
                st.markdown(f"""
                <div class="item-card" style="padding:0.8rem 1rem;">
                    <div style="display:flex;align-items:center;">
                        <div class="step-badge">{i+1}</div>
                        <div>
                            <div class="item-card-title" style="font-size:0.95rem;">{item['product_name']}</div>
                            <div class="item-card-brand">{item['brand']}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            if len(morning) > 4:
                st.caption(f"他 {len(morning)-4} 件")
        else:
            st.markdown('<div class="empty-state"><div class="empty-icon">🌅</div>朝用アイテムがありません</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="section-header">🌙 今日の夜ルーティン</div>', unsafe_allow_html=True)
        if evening:
            for i, item in enumerate(evening[:4]):
                st.markdown(f"""
                <div class="item-card" style="padding:0.8rem 1rem;">
                    <div style="display:flex;align-items:center;">
                        <div class="step-badge">{i+1}</div>
                        <div>
                            <div class="item-card-title" style="font-size:0.95rem;">{item['product_name']}</div>
                            <div class="item-card-brand">{item['brand']}</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            if len(evening) > 4:
                st.caption(f"他 {len(evening)-4} 件")
        else:
            st.markdown('<div class="empty-state"><div class="empty-icon">🌙</div>夜用アイテムがありません</div>', unsafe_allow_html=True)

    if conflicts:
        st.markdown('<div class="section-header">⚠️ 注意が必要な組み合わせ</div>', unsafe_allow_html=True)
        for c in conflicts[:2]:
            sev_icon = "🔴" if c["severity"] == "danger" else "🟡"
            st.warning(f"{sev_icon} **{c['name']}**｜{c['item_a']} × {c['item_b']}")

# ── アイテム登録 ──────────────────────────────────────────────────────────────
elif page == "登録":
    edit_id = st.session_state.get("edit_id")

    if edit_id:
        item_data = get_item_by_id(edit_id)
        st.markdown('<div class="page-title">✏️ アイテム編集</div>', unsafe_allow_html=True)
        st.markdown('<div class="page-subtitle">登録済みアイテムを更新します</div>', unsafe_allow_html=True)
    else:
        item_data = None
        st.markdown('<div class="page-title">➕ アイテム登録</div>', unsafe_allow_html=True)
        st.markdown('<div class="page-subtitle">新しいスキンケアアイテムを追加します</div>', unsafe_allow_html=True)

    with st.form("item_form", clear_on_submit=not bool(edit_id)):
        col1, col2 = st.columns(2)

        with col1:
            cat_options = list(CATEGORIES.keys())
            default_cat_idx = cat_options.index(item_data["category"]) if item_data and item_data["category"] in cat_options else 0
            category = st.selectbox("カテゴリ *", cat_options, index=default_cat_idx)

        with col2:
            sub_options = CATEGORIES[category]
            default_sub_idx = sub_options.index(item_data["subcategory"]) if item_data and item_data["subcategory"] in sub_options else 0
            subcategory = st.selectbox("サブカテゴリ *", sub_options, index=min(default_sub_idx, len(sub_options)-1))

        col3, col4 = st.columns(2)
        with col3:
            brand = st.text_input("ブランド名 *", value=item_data["brand"] if item_data else "", placeholder="例：資生堂、SK-II、COSRX")
        with col4:
            product_name = st.text_input("商品名 *", value=item_data["product_name"] if item_data else "", placeholder="例：クレアボーテ 化粧水")

        ingredients_raw = st.text_area(
            "主な成分（カンマ区切り）",
            value="、".join(item_data["ingredients"]) if item_data else "",
            placeholder="例：ヒアルロン酸、ナイアシンアミド、グリセリン",
            height=80
        )

        time_of_use = st.radio(
            "使用タイミング *",
            TIME_OPTIONS,
            index=TIME_OPTIONS.index(item_data["time_of_use"]) if item_data else 2,
            horizontal=True
        )

        memo = st.text_area("メモ（任意）", value=item_data["memo"] if item_data else "", placeholder="使用感・購入場所・リピート回数など", height=70)

        submitted = st.form_submit_button("💾 保存する", use_container_width=True, type="primary")

        if submitted:
            if not brand.strip() or not product_name.strip():
                st.error("ブランド名と商品名は必須です")
            else:
                ings = [i.strip() for i in ingredients_raw.replace("、", ",").split(",") if i.strip()]
                if edit_id:
                    update_item(edit_id, category, subcategory, brand.strip(), product_name.strip(), ings, time_of_use, memo.strip())
                    st.success("✅ アイテムを更新しました！")
                    st.session_state["edit_id"] = None
                else:
                    insert_item(category, subcategory, brand.strip(), product_name.strip(), ings, time_of_use, memo.strip())
                    st.success("✅ アイテムを登録しました！")
                st.rerun()

    if edit_id:
        if st.button("← キャンセル（編集を終了）"):
            st.session_state["edit_id"] = None
            st.rerun()

    # 登録済み一覧
    st.markdown('<div class="section-header">📋 登録済みアイテム一覧</div>', unsafe_allow_html=True)
    items = get_all_items()
    if items:
        # Filter
        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            search_q = st.text_input("🔍 アイテム検索", placeholder="商品名・ブランドで検索")
        with col_f2:
            filter_time = st.selectbox("タイミング", ["すべて", "朝", "夜", "両方"])

        filtered = items
        if search_q:
            q = search_q.lower()
            filtered = [i for i in filtered if q in i["product_name"].lower() or q in i["brand"].lower()]
        if filter_time != "すべて":
            filtered = [i for i in filtered if i["time_of_use"] == filter_time]

        for item in filtered:
            render_item_card(item, show_actions=True)
    else:
        st.markdown('<div class="empty-state"><div class="empty-icon">📦</div>まだアイテムが登録されていません</div>', unsafe_allow_html=True)

# ── 朝/夜ルーティン ──────────────────────────────────────────────────────────
elif page in ["朝", "夜"]:
    if page == "朝":
        st.markdown('<div class="page-title">☀️ 朝ルーティン</div>', unsafe_allow_html=True)
        st.markdown('<div class="page-subtitle">Morning skincare routine</div>', unsafe_allow_html=True)
        icon = "☀️"
        items = get_items_by_time("朝")
    else:
        st.markdown('<div class="page-title">🌙 夜ルーティン</div>', unsafe_allow_html=True)
        st.markdown('<div class="page-subtitle">Evening skincare routine</div>', unsafe_allow_html=True)
        icon = "🌙"
        items = get_items_by_time("夜")

    tab1, tab2 = st.tabs([f"{icon} ルーティン一覧", "📊 カテゴリ別"])

    with tab1:
        if items:
            # Sort order controls
            st.caption(f"💡 計 {len(items)} ステップ｜並び順は「ステップを上げる/下げる」ボタンで変更できます")
            for idx, item in enumerate(items):
                col_card, col_up, col_down = st.columns([10, 1, 1])
                with col_card:
                    render_item_card(item, show_actions=False, step_num=idx+1)
                with col_up:
                    if idx > 0 and st.button("⬆️", key=f"up_{page}_{item['id']}"):
                        prev = items[idx-1]
                        update_sort_order(item["id"], prev["sort_order"])
                        update_sort_order(prev["id"], item["sort_order"])
                        st.rerun()
                with col_down:
                    if idx < len(items)-1 and st.button("⬇️", key=f"dn_{page}_{item['id']}"):
                        nxt = items[idx+1]
                        update_sort_order(item["id"], nxt["sort_order"])
                        update_sort_order(nxt["id"], item["sort_order"])
                        st.rerun()
        else:
            st.markdown(f'<div class="empty-state"><div class="empty-icon">{icon}</div>{"朝" if page=="朝" else "夜"}用のアイテムがありません。<br>「アイテム登録」から追加しましょう！</div>', unsafe_allow_html=True)

    with tab2:
        if items:
            from collections import defaultdict
            by_cat = defaultdict(list)
            for item in items:
                by_cat[item["category"]].append(item)

            for cat, cat_items in by_cat.items():
                st.markdown(f'<div class="section-header">{cat}</div>', unsafe_allow_html=True)
                cols = st.columns(min(len(cat_items), 3))
                for ci, item in enumerate(cat_items):
                    with cols[ci % 3]:
                        time_class = {"朝": "time-morning", "夜": "time-evening", "両方": "time-both"}.get(item["time_of_use"], "time-both")
                        st.markdown(f"""
                        <div class="item-card">
                            <div class="item-card-title">{item['product_name']}</div>
                            <div class="item-card-brand">🏷️ {item['brand']}</div>
                            <div style="margin-top:0.4rem;">
                                <span class="item-card-time {time_class}">{item['time_of_use']}</span>
                            </div>
                            <div class="item-card-category">{item['subcategory']}</div>
                        </div>
                        """, unsafe_allow_html=True)
        else:
            st.info("アイテムがありません")

# ── 相性診断 ─────────────────────────────────────────────────────────────────
elif page == "診断":
    st.markdown('<div class="page-title">🔬 相性診断</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">成分の組み合わせチェックで肌トラブルを防ぎましょう</div>', unsafe_allow_html=True)

    items = get_all_items()

    if not items:
        st.markdown('<div class="empty-state"><div class="empty-icon">🧪</div>アイテムを登録してから診断してください</div>', unsafe_allow_html=True)
    else:
        st.info(f"📦 現在 **{len(items)}** 件のアイテムを診断中…")

        all_ings_flat = []
        for item in items:
            all_ings_flat.extend(item["ingredients"])

        if not any(all_ings_flat):
            st.warning("⚠️ 成分が登録されていないアイテムがあります。アイテム編集から成分を追加すると診断精度が上がります。")

        conflicts = check_compatibility(items)

        if not conflicts:
            st.success("✅ 危険な成分の組み合わせは検出されませんでした！お使いのルーティンは安全です。")
            st.balloons()
        else:
            danger = [c for c in conflicts if c["severity"] == "danger"]
            caution = [c for c in conflicts if c["severity"] == "caution"]

            if danger:
                st.markdown('<div class="section-header">🔴 要注意：使用を避けるべき組み合わせ</div>', unsafe_allow_html=True)
                for c in danger:
                    st.markdown(f"""
                    <div class="conflict-danger">
                        <div class="conflict-title">🔴 {c['name']}</div>
                        <div class="conflict-items">対象アイテム：{c['item_a']} × {c['item_b']}</div>
                        <div class="conflict-reason">{c['reason']}</div>
                    </div>
                    """, unsafe_allow_html=True)

            if caution:
                st.markdown('<div class="section-header">🟡 注意：使い方に気をつけて</div>', unsafe_allow_html=True)
                for c in caution:
                    st.markdown(f"""
                    <div class="conflict-caution">
                        <div class="conflict-title">🟡 {c['name']}</div>
                        <div class="conflict-items">対象アイテム：{c['item_a']} × {c['item_b']}</div>
                        <div class="conflict-reason">{c['reason']}</div>
                    </div>
                    """, unsafe_allow_html=True)

        # 全成分一覧
        with st.expander("🧪 登録済みアイテムの成分一覧を確認"):
            for item in items:
                if item["ingredients"]:
                    st.markdown(f"**{item['product_name']}**（{item['brand']}）")
                    st.caption("　" + "、".join(item["ingredients"]))
                else:
                    st.markdown(f"**{item['product_name']}**（{item['brand']}）— *成分未登録*")

# ── レコメンド ────────────────────────────────────────────────────────────────
elif page == "レコメンド":
    st.markdown('<div class="page-title">💡 レコメンド</div>', unsafe_allow_html=True)
    st.markdown('<div class="page-subtitle">あなたのルーティンをもっと良くするためのアドバイス</div>', unsafe_allow_html=True)

    items = get_all_items()
    recs = generate_recommendations(items)

    st.markdown(f"現在の **{len(items)}** 件のアイテムをもとに、パーソナライズされたアドバイスを提案します。")
    st.divider()

    if not recs:
        st.success("🎉 素晴らしいルーティンです！現時点では追加アドバイスはありません。")
    else:
        for rec in recs:
            sugg_html = ""
            if rec.get("suggestions"):
                sugg_html = "<div class='rec-suggestions'>💬 例：" + " / ".join(rec["suggestions"]) + "</div>"
            st.markdown(f"""
            <div class="rec-card">
                <div class="rec-title">{rec['icon']} {rec['title']}</div>
                <div class="rec-detail">{rec['detail']}</div>
                {sugg_html}
            </div>
            """, unsafe_allow_html=True)

    # 現在のルーティン成分まとめ
    if items:
        st.divider()
        st.markdown('<div class="section-header">📊 現在のルーティン成分まとめ</div>', unsafe_allow_html=True)

        all_ings = []
        for item in items:
            all_ings.extend(item["ingredients"])

        if all_ings:
            from collections import Counter
            counts = Counter(all_ings)
            top = counts.most_common(15)

            st.caption("複数アイテムに含まれる成分（重複含む）")
            cols = st.columns(3)
            for i, (ing, cnt) in enumerate(top):
                with cols[i % 3]:
                    st.markdown(f"""
                    <div style="background:rgba(255,255,255,0.7);border-radius:10px;padding:0.5rem 0.8rem;margin-bottom:0.5rem;border:1px solid #f8bbd0;">
                        <span style="font-weight:600;color:#880e4f;">{ing}</span>
                        <span style="float:right;color:#c06090;font-size:0.8rem;">{cnt}件</span>
                    </div>
                    """, unsafe_allow_html=True)
        else:
            st.info("アイテムに成分を登録すると、成分の分析が表示されます。")
