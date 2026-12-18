// What Cairn uses from CodeMirror 6. The build exposes these as window.CM for app/index.html.
export {EditorState,StateField,StateEffect,Compartment,Annotation,RangeSetBuilder} from "@codemirror/state";
export {EditorView,keymap,placeholder,Decoration,WidgetType,ViewPlugin} from "@codemirror/view";
export {history,historyKeymap,standardKeymap,insertNewline,undo,redo} from "@codemirror/commands";
