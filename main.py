import streamlit as st

st.set_page_config(page_title="Bacteria Grid Puzzle", layout="centered")

# --- Sidebar ---
st.sidebar.title("Settings")
target_size = st.sidebar.slider("Target square size", 2, 6, 4)
if st.sidebar.button("Reset"):
    st.session_state.clear()

st.sidebar.markdown("---")
st.sidebar.markdown(
    "**Rules:** Click a bacterium to split it. "
    "It vanishes and two new bacteria appear: one above and one to the right. "
    "Both destination cells must be empty. "
    f"Clear the {target_size}×{target_size} shaded target region to win!"
)

# --- State init ---
if "grid" not in st.session_state:
    # Start with one bacterium at bottom-left of target region
    st.session_state.grid = {(0, 0)}
    st.session_state.moves = 0
    st.session_state.history = []
    st.session_state.message = ""

grid: set = st.session_state.grid
target_cells = {(r, c) for r in range(target_size) for c in range(target_size)}

# Dynamic grid bounds: always show at least target_size+2, expand when bacteria reach edges
max_row = max((r for r, _ in grid), default=0)
max_col = max((c for _, c in grid), default=0)
display_rows = max(target_size, max_row + 1) + 2
display_cols = max(target_size, max_col + 1) + 2


def do_split(row: int, col: int):
    up = (row + 1, col)
    right = (row, col + 1)
    if up in grid or right in grid:
        st.session_state.message = "Cannot split — destination cells not empty."
        return
    st.session_state.history.append(frozenset(grid))
    grid.discard((row, col))
    grid.add(up)
    grid.add(right)
    st.session_state.moves += 1
    st.session_state.message = ""


# --- Title ---
st.title("🦠 Bacteria Grid Puzzle")
st.caption(
    "From 3Blue1Brown — click a bacterium to split it up & right. "
    f"Clear the {target_size}×{target_size} shaded square!"
)

# --- Win check ---
if not (grid & target_cells):
    st.balloons()
    st.success(f"You cleared the target in {st.session_state.moves} moves!")

# --- Message ---
if st.session_state.message:
    st.warning(st.session_state.message)

# --- Info bar ---
col_info1, col_info2 = st.columns(2)
col_info1.metric("Moves", st.session_state.moves)
if col_info2.button("Undo") and st.session_state.history:
    st.session_state.grid = set(st.session_state.history.pop())
    st.session_state.moves -= 1
    st.session_state.message = ""
    st.rerun()

# --- Grid ---
# Custom CSS for grid buttons
st.markdown(
    """
    <style>
    div[data-testid="stHorizontalBlock"] button {
        width: 100%;
        aspect-ratio: 1;
        min-height: 2.5rem;
        padding: 0;
        font-size: 1.4rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

for row in range(display_rows - 1, -1, -1):
    cols = st.columns(display_cols)
    for col in range(display_cols):
        with cols[col]:
            is_target = (row, col) in target_cells
            is_occupied = (row, col) in grid
            if is_occupied:
                if st.button("🦠", key=f"{row}_{col}"):
                    do_split(row, col)
                    st.rerun()
            else:
                label = "·" if is_target else ""
                st.button(label, key=f"{row}_{col}", disabled=True)
