import streamlit.components.v1 as components


def bind_flashcard_hotkeys():
    """Hỗ trợ phím mũi tên trái (<-) và phải (->) với chống dội phím (throttle)."""
    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            if (doc._fcHotkeyBound) return;
            doc._fcHotkeyBound = true;
            let lastKeyTs = 0;
            doc.addEventListener('keydown', function(e) {
                const tag = (e.target && e.target.tagName) ? e.target.tagName.toLowerCase() : '';
                if (tag === 'input' || tag === 'textarea' || e.target.isContentEditable) return;
                const now = Date.now();
                if (now - lastKeyTs < 140) return;
                if (e.key === 'ArrowLeft') {
                    const btn = Array.from(doc.querySelectorAll('button')).find(b => b.innerText.includes('Thẻ trước'));
                    if (btn && !btn.disabled) {
                        lastKeyTs = now;
                        btn.click();
                    }
                } else if (e.key === 'ArrowRight') {
                    const btn = Array.from(doc.querySelectorAll('button')).find(b => b.innerText.includes('Thẻ tiếp theo'));
                    if (btn && !btn.disabled) {
                        lastKeyTs = now;
                        btn.click();
                    }
                }
            });
        })();
        </script>
        """,
        height=0,
    )