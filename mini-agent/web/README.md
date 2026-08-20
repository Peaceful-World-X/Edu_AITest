# minimal-agent Web UI

这是 [minimal-agent](../README.md) 的 React + TypeScript 聊天前端。它基于 [`@assistant-ui/react`](https://www.assistant-ui.com/)，通过定制的 `LocalRuntime` 适配器，从 FastAPI 后端以 SSE 流式接收智能体响应。

## 快速开始

```bash
npm install
npm run dev        # Vite 开发服务器：http://localhost:5173
```

开发服务器会将 `/api/*` 代理到 `http://localhost:8000`，并移除 `/api` 前缀，因此 FastAPI 后端必须单独启动。生产构建时，请通过 `VITE_API_BASE_URL` 设置服务端地址。

其他脚本：

```bash
npm run build      # tsc -b && vite build → dist/
npm run lint       # ESLint（TypeScript 与 React Hooks 规则）
npm run preview    # 在本地预览生产构建
```

## 目录结构

| 路径 | 内容 |
|---|---|
| `src/api/` | HTTP 与 SSE 客户端函数；`sendMessage` 是遍历 SSE 事件的异步生成器 |
| `src/lib/sse.ts` | 将原始 SSE 流解析为带类型的 `delta`、`reasoning`、`assistant`、`tool_result`、`error` 与 `done` 事件 |
| `src/hooks/use-chat-runtime.ts` | 集成层：将服务端历史转换为 assistant-ui 消息，并将 SSE 流适配为 `useLocalRuntime` |
| `src/components/chat/` | 会话、消息、推理与 Markdown/Shiki 组件 |
| `src/components/markdown/` | 特定代码围栏语言的富渲染器，见下文 |
| `src/components/tools/` | **工具调用渲染**，见下文 |
| `src/types/` | 服务端 API Schema 对应的 TypeScript 类型 |

样式使用 Tailwind CSS v4（配置位于 `src/index.css`，没有 `tailwind.config`）。浅色与深色主题由 `<html>` 上的 `.dark` 类控制，切换逻辑位于 `src/hooks/use-theme.ts`。

## 富代码围栏

助手消息通过 `makeMarkdownText` 渲染，该函数在 `src/components/chat/ChatPanel.tsx` 中配置。其 `componentsByLanguage` 选项会将围栏语言映射到 `src/components/markdown/` 中的定制渲染器：

- **`html`**：代码块标题会出现 **Preview** 按钮，在对话框内以 `<iframe sandbox="allow-scripts" srcDoc=…>` 预览标记。不要加入 `allow-same-origin`，它与 `allow-scripts` 组合后会让预览内容逃逸沙箱并访问当前源。
- **`svg` / `xml`**：完整 SVG 文档会以 DOMPurify（SVG profile，禁止 `foreignObject`/`script`，上限 256 KiB）清洗后，在 Shadow Root 中实时渲染，防止样式泄漏到应用。可在渲染视图与源码视图之间切换；非 SVG XML 使用普通高亮。
- **`mermaid`**：通过按需加载的 mermaid 包渲染图表（`securityLevel: "strict"`，主题跟随深色模式）。消息流式生成期间显示占位内容；无效图表会回退为高亮源码。

三类预览共用缩放对话框（`PreviewDialog.tsx` + `use-zoom.ts`）。SVG 与 Mermaid 在渲染完成后会显示自己的 **Preview** 按钮；所有对话框都支持 `+`、`-`、重置，以及 Ctrl/Command + 鼠标滚轮（含触控板双指缩放）。

如需支持另一种围栏语言，请创建接受 assistant-ui `SyntaxHighlighterProps` 的组件（若只修改标题则接受 `CodeHeaderProps`），并在 `componentsByLanguage` 中注册。必须始终保留普通高亮源码作为回退，因为流式中的围栏可能尚未完整。

## 工具调用如何渲染

当智能体调用工具时，UI 会在消息流中显示可折叠卡片：工具名称、上下文副标题（文件路径、命令、查询等）、状态徽章以及可展开的内容。

相关实现全部位于 `src/components/tools/`：

1. **`index.tsx` - `buildToolUIs`**：启动时从 `GET /tools` 获取工具名称，并为每个工具注册 assistant-ui 工具 UI。没有注册 UI 的工具调用会被 assistant-ui 隐藏，因此每个工具都必须注册。该模块也会将 assistant-ui 消息状态和结果数据映射为下文的四种 `ToolStatus`。
2. **`registry.ts` - `TOOL_RENDERERS`**：工具名称到专用渲染器的 `Record<string, FC<ToolRenderProps>>` 映射。未列出的工具使用通用渲染器。
3. **`ToolCallRenderer.tsx`**：通用回退渲染器，显示格式化的参数 JSON、可滚动的原始结果，并预览结果中嵌入的 `data:image/...` URI。
4. **`ToolCallCard.tsx`**：共享的可折叠卡片外壳和内容构建块。专用与通用渲染器都组合它使用。

### 渲染器接收的内容

```ts
interface ToolRenderProps {
  name: string;                     // 工具名称，例如 "read_file"
  args: Record<string, unknown>;    // 已解析的工具参数
  result: unknown;                  // 工具结果；执行期间为 undefined
  status: ToolStatus;               // "running" | "complete" | "error" | "interrupted"
}
```

需要理解两个约定：

- **`result` 是服务端格式化后的字符串。** 每个后端工具的 `render_result_for_assistant`（位于 `minimal_agent/src/minimal_agent/tools/builtin/<tool>/tool.py`）决定模型和 UI 看到的结果。解析结果的渲染器会依赖此格式，因此应在注释中链接对应后端文件；解析失败时应回退到原始文本，而不是渲染错误内容。
- **失败结果也是字符串。** 后端使用 `error:`、`invalid arguments:`、`validation failed:`、`permission error:`、`permission denied:`、`tool error:` 等前缀（见 `tools/dispatcher.py`）。`buildToolUIs` 会检测这些前缀并传入 `status === "error"`，渲染器无需自行判断。

| `status` | 含义 | 渲染器职责 |
|---|---|---|
| `running` | 已宣布调用，结果尚未到达 | `args` 完整，`result` 为 `undefined` |
| `complete` | 成功完成 | 解析并渲染结果 |
| `error` | 结果包含错误字符串 | 原样以红色显示，不要解析 |
| `interrupted` | 当前轮次在调用中被取消 | 结果可能永远不会到达 |

## 为新工具编写渲染器

假设后端新增 `get_weather` 工具（仅为示例），其结果为 `"72°F, partly cloudy in San Francisco"`，参数为 `{ location: string }`。

**1. 了解约定。** 阅读 `minimal_agent/src/minimal_agent/tools/builtin/<your_tool>/` 下的 `schema.py`（参数）和 `render_result_for_assistant`（结果字符串）。

**2. 创建 `src/components/tools/renderers/GetWeather.tsx`：**

```tsx
import { ToolCallCard, ResultSection } from "../ToolCallCard";
import type { ToolRenderProps } from "../types";

export function GetWeatherRenderer({ name, args, result, status }: ToolRenderProps) {
  const location = typeof args.location === "string" ? args.location : "";

  return (
    <ToolCallCard name={name} status={status} subtitle={location}>
      <ResultSection result={result} status={status}>
        {typeof result === "string" ? (
          <p className="text-sm p-3 rounded-lg bg-[hsl(var(--claude-hover))]">
            {result}
          </p>
        ) : undefined}
      </ResultSection>
    </ToolCallCard>
  );
}
```

`ResultSection` 会处理错误和回退情形：`status === "error"` 时忽略子节点并将原始结果标红；子节点为 `undefined` 时显示原始结果；其他情况使用富渲染。

**3. 在 `registry.ts` 中注册：**

```ts
import { GetWeatherRenderer } from "./renderers/GetWeather";

export const TOOL_RENDERERS: Record<string, FC<ToolRenderProps>> = {
  // ...
  get_weather: GetWeatherRenderer,
};
```

完成后，`buildToolUIs` 会自动识别，因为工具名称来自服务端。

### 构建块

| 组件 | 用途 |
|---|---|
| `ToolCallCard` | 卡片外壳。始终作为渲染器的根元素。`subtitle` 是折叠状态下的一行上下文，会被截断。 |
| `ResultSection` | “结果”内容区。将错误路由到红色原始块，将无法解析的结果路由到普通原始块，因此自定义渲染只需处理成功输出。 |
| `ArgsSection` | 参数 JSON 的格式化展示，只有在原始参数确实有用时使用。 |
| `SectionLabel` | 内容区上方的小型弱化标题。 |
| `RawResult` | 用于原始文本的可滚动 `<pre>`，提供 `isError` 红色变体。 |
| `CodeBlock` (`CodeBlock.tsx`) | Shiki 高亮代码。使用 `src/lib/code-language.ts` 的 `languageForPath()` 从路径推断语言，或传入 `"diff"`。 |
| `ToolMarkdown` (`ToolMarkdown.tsx`) | 渲染说明性结果的 Markdown；助手自身的 Markdown 组件绑定消息上下文，不能用于任意字符串。 |

### 实践建议

- **优先使用 `args` 渲染。** 参数会早于结果到达，因此基于 `old_string`/`new_string` 的差异视图（见 `renderers/EditFile.tsx`）或基于写文件参数的文件内容，可以在工具仍执行时显示。
- **检查每个字段。** 流式期间 `args` 可能为空，`result` 可能是 `undefined`；应使用 `typeof args.x === "string"` 检查，而不是强制类型转换。
- **限制高度。** 结果可能很大，对无界内容使用 `max-h-*` 与 `overflow-y-auto`；上述构建块已经处理了这一点。
- **解析失败应安全回退。** 格式不匹配时从解析器返回 `null`/`undefined`，由 `ResultSection` 显示原始文本。渲染器不能成为结果不可见的原因。
- **以现有渲染器为参考。** `renderers/ReadFile.tsx`（解析与高亮）、`renderers/RunShell.tsx`（终端样式）和 `renderers/WebSearch.tsx`（带回退的结构化解析）覆盖了常见形态。
