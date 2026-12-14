import {
  Button,
  DialogButton,
  Field,
  Focusable,
  ModalRoot,
  TextField,
  ToggleField,
} from "@decky/ui";
import { toaster } from "@decky/api";
import { useState, type ReactNode } from "react";
import { FaTrashAlt } from "react-icons/fa";
import { addPresetItem, getState, removePresetItem, setPresetItem } from "./api";
import { MangoHudConfigHelperTexts } from "./helperTexts";
import type { MangoHudConfig, ParamKind, PresetItem } from "./state";

const MAX_RESULTS = 20;

interface PresetItemsModalProps {
  presetIndex: number;
  initialItems: PresetItem[];
  paramKinds?: Record<string, ParamKind>;
  onDone?(): void | Promise<void>;
  closeModal?(): void;
}

function helperText(key: string): string {
  return MangoHudConfigHelperTexts[key as keyof MangoHudConfig] ?? "";
}

function hintFor(kind: ParamKind): string {
  if (kind === "position") return "top-right";
  if (kind === "int") return "123";
  if (kind === "float") return "123.45";
  return "value";
}

function parseDraft(kind: ParamKind, raw: string): number | null {
  if (kind === "int") {
    const parsed = Number.parseInt(raw, 10);
    return Number.isNaN(parsed) ? null : parsed;
  }
  if (kind === "float") {
    const parsed = Number.parseFloat(raw);
    return Number.isNaN(parsed) ? null : parsed;
  }
  return null;
}

function usePresetItems(presetIndex: number, initialItems: PresetItem[]) {
  const [items, setItems] = useState<PresetItem[]>(initialItems);
  const [busy, setBusy] = useState(false);

  const report = (title: string, caught: unknown) =>
    toaster.toast({ title, body: String(caught) });

  const run = async (action: () => Promise<void>) => {
    if (busy) return;
    setBusy(true);
    try {
      await action();
      const fresh = await getState();
      setItems(fresh.presets[presetIndex].items);
    } catch (caught) {
      report("MangoHud config change failed", caught);
    } finally {
      setBusy(false);
    }
  };

  return { items, busy, run, report };
}

function ModalFrame({
  title,
  onDone,
  closeModal,
  children,
}: {
  title: string;
  onDone?(): void | Promise<void>;
  closeModal?(): void;
  children: ReactNode;
}) {
  return (
    <ModalRoot closeModal={closeModal} onCancel={closeModal}>
      <div style={{ padding: "16px", minWidth: "420px" }}>
        <h2 style={{ margin: "0 0 12px", fontSize: "18px" }}>{title}</h2>
        <div style={{ maxHeight: "420px", overflowY: "auto" }}>{children}</div>
        <Focusable
          flow-children="row"
          style={{ display: "flex", justifyContent: "flex-end", gap: "8px", marginTop: "16px" }}
        >
          <DialogButton onClick={() => closeModal?.()}>Close</DialogButton>
          <DialogButton
            onClick={() => {
              void Promise.resolve(onDone?.()).then(() => closeModal?.());
            }}
          >
            Done
          </DialogButton>
        </Focusable>
      </div>
    </ModalRoot>
  );
}

export function AddItemsModal({
  presetIndex,
  initialItems,
  paramKinds,
  onDone,
  closeModal,
}: PresetItemsModalProps) {
  const preset = presetIndex + 1;
  const { items, busy, run } = usePresetItems(presetIndex, initialItems);
  const [query, setQuery] = useState("");

  const assigned = new Set(items.map((item) => item.key));
  const results = Object.keys(paramKinds ?? {})
    .filter(
      (key) =>
        !assigned.has(key) && (query === "" || key.includes(query.trim().toLowerCase())),
    )
    .slice(0, MAX_RESULTS);

  return (
    <ModalFrame
      title={`Add items to Preset ${preset}`}
      onDone={onDone}
      closeModal={closeModal}
    >
      <Field label="Search items" childrenLayout="below" childrenContainerWidth="max">
        <TextField
          value={query}
          disabled={busy}
          onChange={(event) => setQuery(event.currentTarget.value)}
          style={{ width: "100%" }}
        />
      </Field>
      {results.map((key) => (
        <Button
          key={key}
          disabled={busy}
          onClick={() => void run(() => addPresetItem(preset, key))}
          style={{
            display: "flex",
            width: "100%",
            minHeight: "24px",
            height: "auto",
            fontSize: "12px",
            padding: "3px 6px",
            marginTop: "2px",
            textAlign: "left",
            justifyContent: "flex-start",
            alignItems: "baseline",
            whiteSpace: "normal",
          }}
        >
          <span>{key}</span>
          <span
            style={{
              fontSize: "11px",
              fontStyle: "italic",
              color: "#969b9e",
              marginLeft: "8px",
            }}
          >
            {helperText(key)}
          </span>
        </Button>
      ))}
    </ModalFrame>
  );
}

export function EditItemsModal({
  presetIndex,
  initialItems,
  onDone,
  closeModal,
}: PresetItemsModalProps) {
  const preset = presetIndex + 1;
  const { items, busy, run, report } = usePresetItems(presetIndex, initialItems);
  const [drafts, setDrafts] = useState<Record<string, string>>({});

  const commitDraft = (item: PresetItem) => {
    const raw = (drafts[item.key] ?? "").trim();
    if (raw === "" || raw === String(item.value)) return;

    setDrafts((current) => {
      const next = { ...current };
      delete next[item.key];
      return next;
    });

    if (item.kind === "int" || item.kind === "float") {
      const parsed = parseDraft(item.kind, raw);
      if (parsed === null) {
        report(`Invalid value for ${item.key}`, `expected a number like ${hintFor(item.kind)}`);
        return;
      }
      void run(() => setPresetItem(preset, item.key, parsed));
      return;
    }

    void run(() => setPresetItem(preset, item.key, raw));
  };

  const flushDrafts = async () => {
    for (const item of items) {
      const raw = (drafts[item.key] ?? "").trim();
      if (raw === "" || raw === String(item.value)) continue;
      if (item.kind === "int" || item.kind === "float") {
        const parsed = parseDraft(item.kind, raw);
        if (parsed === null) continue;
        await setPresetItem(preset, item.key, parsed);
      } else {
        await setPresetItem(preset, item.key, raw);
      }
    }
  };

  return (
    <ModalFrame
      title={`Edit items in Preset ${preset}`}
      onDone={async () => {
        await flushDrafts();
        await onDone?.();
      }}
      closeModal={closeModal}
    >
      {items.map((item) => (
        <div
          key={item.key}
          style={{ display: "flex", gap: "4px", width: "100%", alignItems: "flex-start" }}
        >
          <Button
            disabled={busy}
            onClick={() => void run(() => removePresetItem(preset, item.key))}
            style={{
              width: "36px",
              height: "26px",
              padding: "0",
              minWidth: "0",
              flex: "none",
              marginTop: "6px",
            }}
          >
            <FaTrashAlt style={{ fontSize: "12px" }} />
          </Button>
          <div style={{ flex: 1, minWidth: 0 }}>
            {item.kind === "bool" ? (
              <ToggleField
                label={item.key}
                description={helperText(item.key)}
                disabled={busy}
                checked={item.value === true}
                bottomSeparator="none"
                onChange={(value) => void run(() => setPresetItem(preset, item.key, value))}
              />
            ) : (
              <Field
                label={item.key}
                description={`${helperText(item.key)} (e.g. ${hintFor(item.kind)})`}
                childrenLayout="below"
                childrenContainerWidth="max"
                bottomSeparator="none"
              >
                <TextField
                  value={drafts[item.key] ?? String(item.value)}
                  disabled={busy}
                  onChange={(event) =>
                    setDrafts((current) => ({
                      ...current,
                      [item.key]: event.currentTarget.value,
                    }))
                  }
                  onBlur={() => commitDraft(item)}
                  style={{ width: "100%" }}
                />
              </Field>
            )}
          </div>
        </div>
      ))}
    </ModalFrame>
  );
}
