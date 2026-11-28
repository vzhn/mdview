# Sample document

Markdown Viewer renders **GitHub-flavoured Markdown** with `inline code`,
~~strikethrough~~, and links like https://www.gnome.org.

## Code

```python
def fib(n: int) -> int:
    """Return the n-th Fibonacci number."""
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
```

## Table

| Feature        | Supported |
|----------------|:---------:|
| Tables         | yes       |
| Task lists     | yes       |
| Live reload    | yes       |

## Tasks

- [x] Render Markdown
- [x] Follow the system dark style
- [ ] Your next idea

> Files reload automatically when they change on disk.
