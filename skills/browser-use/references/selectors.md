# Selectors & Element Interaction

## The Ref System (Index-Based)

Browser-use uses **numeric indices** instead of CSS selectors. LLMs see:
```
[1] <button>Sign In</button>
[2] <input type="text" placeholder="Search">
[3] <a href="/about">About Us</a>
[4] <select id="country">
      <option>USA</option>
      <option>Canada</option>
    </select>
```

### Index in Actions
```json
{"action": [{"click_element": {"index": 1}}]}
{"action": [{"input_text": {"index": 2, "text": "query"}}]}
```

### Get Element by Index
```python
# Get element
element = await browser_session.get_element_by_index(5)

# Get full selector map
selector_map = await browser_session.get_selector_map()
# {1: EnhancedDOMTreeNode, 2: EnhancedDOMTreeNode, ...}
```

## Finding Elements

### By Index (Primary)
```python
element = await browser_session.get_element_by_index(5)
```

### By ID Attribute
```python
index = await browser_session.get_index_by_id('login-button')
if index:
    element = await browser_session.get_element_by_index(index)
```

### By Class Name
```python
index = await browser_session.get_index_by_class('submit-btn')
```

### By Coordinates
```python
element = await browser_session.get_dom_element_at_coordinates(x=500, y=300)
```

### By Attributes (Custom Search)
```python
selector_map = await browser_session.get_selector_map()

for idx, element in selector_map.items():
    attrs = element.attributes or {}
    if attrs.get('data-testid') == 'submit':
        found_index = idx
        break
```

## XPath Generation

Every element has an auto-generated XPath:
```python
element = await browser_session.get_element_by_index(5)
print(element.xpath)
# Output: 'html/body/div[2]/form/button'
```

### XPath Features
- 1-based indexing (XPath standard)
- Omits index if element is unique
- Stops at shadow DOM boundaries
- Stops at iframe boundaries

## Accessibility Tree

### EnhancedAXNode Structure
```python
@dataclass
class EnhancedAXNode:
    ax_node_id: str
    ignored: bool
    role: str | None       # 'button', 'link', 'textbox', etc.
    name: str | None       # Accessible name (visible text)
    description: str | None
    properties: list       # checked, disabled, expanded, etc.
```

### Access AX Data
```python
element = await browser_session.get_element_by_index(5)

if element.ax_node:
    print(f"Role: {element.ax_node.role}")
    print(f"Name: {element.ax_node.name}")
    print(f"Properties: {element.ax_node.properties}")
```

## Element Detection (Clickability)

### Detection Layers
Browser-use determines clickability via:

1. **JS Event Listeners**
   ```python
   element.has_js_click_listener  # True if click handler detected
   ```

2. **Native Interactive Tags**
   ```python
   interactive_tags = {
       'button', 'input', 'select', 'textarea',
       'a', 'details', 'summary', 'option'
   }
   ```

3. **ARIA Roles**
   ```python
   interactive_roles = {
       'button', 'link', 'menuitem', 'option',
       'radio', 'checkbox', 'tab', 'textbox',
       'combobox', 'slider', 'spinbutton'
   }
   ```

4. **Event Attributes**
   ```python
   interactive_attrs = {
       'onclick', 'onmousedown', 'tabindex'
   }
   ```

5. **Cursor Style**
   ```python
   if element.snapshot_node.cursor_style == 'pointer':
       # Considered clickable
   ```

## Element Interaction

### Click
```python
element = await browser_session.get_element_by_index(5)
await element.click(
    button='left',        # 'left', 'right', 'middle'
    click_count=1,        # 1 or 2 (double-click)
    modifiers=['Control'] # 'Alt', 'Control', 'Meta', 'Shift'
)
```

### Fill Text
```python
await element.fill("Hello World", clear=True)
await element.fill(" more text", clear=False)  # Append
```

### Select Dropdown
```python
await element.select_option("usa")
await element.select_option(["opt1", "opt2"])  # Multi-select
```

### Hover & Focus
```python
await element.hover()
await element.focus()
```

### Checkbox/Radio
```python
await element.check()  # Toggle checkbox/radio
```

### Get Attributes
```python
value = await element.get_attribute('value')
href = await element.get_attribute('href')
```

### Get Bounding Box
```python
box = await element.get_bounding_box()
# {'x': 100, 'y': 200, 'width': 150, 'height': 40}
```

### Execute JavaScript on Element
```python
text = await element.evaluate("() => this.textContent")
await element.evaluate("(color) => this.style.color = color", "red")
```

## Element Hashing

### Exact Hash
```python
hash_value = hash(element)
# Based on: parent path + all attributes + AX name
```

### Stable Hash (Ignores Dynamic Classes)
```python
stable_hash = element.compute_stable_hash()
# Filters out: focus, hover, animation classes
# Useful for cross-session matching
```

## Static Attributes

Attributes preserved across page changes:
```python
STATIC_ATTRIBUTES = {
    'class', 'id', 'name', 'type', 'placeholder',
    'aria-label', 'title', 'role', 'data-testid',
    'data-test', 'data-cy', 'for', 'aria-describedby'
}
```

## DOM Serialization for LLM

### Included Attributes
```python
DEFAULT_INCLUDE_ATTRIBUTES = [
    'title', 'type', 'checked', 'id', 'name', 'role',
    'value', 'placeholder', 'aria-label', 'aria-expanded',
    'pattern', 'min', 'max', 'required', 'disabled'
]
```

### Custom Attributes
```python
agent = Agent(
    task="...",
    llm=llm,
    include_attributes=['data-testid', 'data-component'],
)
```

## Visibility Checking

### Automatic Visibility
```python
element.is_visible  # True if rendered and in viewport
```

### Visibility Criteria
1. CSS: `display != 'none'`, `visibility != 'hidden'`, `opacity > 0`
2. Within viewport (1000px buffer)
3. Parent frames visible
4. Scroll position considered

## Complete Example

```python
import asyncio
from browser_use import Agent, Browser, ChatBrowserUse

async def interact_with_elements():
    browser = Browser(headless=False)
    llm = ChatBrowserUse(model='bu-2-0')

    agent = Agent(
        task="Go to example.com",
        llm=llm,
        browser=browser
    )
    await agent.run(max_steps=3)

    # Get browser session
    session = agent.browser_session

    # Get all interactive elements
    selector_map = await session.get_selector_map()
    print(f"Found {len(selector_map)} interactive elements")

    # Find specific element
    for idx, el in selector_map.items():
        if el.node_name.lower() == 'a' and el.ax_node:
            print(f"[{idx}] Link: {el.ax_node.name}")

    # Interact with element
    element = await session.get_element_by_index(1)
    if element:
        print(f"Element XPath: {element.xpath}")
        print(f"Visible: {element.is_visible}")
        print(f"Has click handler: {element.has_js_click_listener}")

        # Get bounding box
        box = await element.get_bounding_box()
        print(f"Position: {box}")

        # Execute JS
        text = await element.evaluate("() => this.textContent")
        print(f"Text: {text}")

asyncio.run(interact_with_elements())
```
