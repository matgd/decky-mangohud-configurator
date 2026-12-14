import {
  ButtonItem,
  ConfirmModal,
  PanelSectionRow,
  ScrollPanel,
  TextField,
  ToggleField,
} from "@decky/ui";
import { toaster } from "@decky/api";
import { Fragment, useState } from "react";
import { addPresetItem, getState, removePresetItem, setPresetItem } from "./api";
import { MangoHudConfigHelperTexts } from "./helperTexts";
import type { MangoHudConfig, ParamKind, PresetItem } from "./state";

const MAX_RESULTS = 20;

interface PresetItemsModalProps {
  presetIndex: number;
  initialItems: PresetItem[];
  paramKinds: Record<string, ParamKind>;
  onDone?(): void;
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

export function PresetItemsModal({
  presetIndex,
  initialItems,
  paramKinds,
  onDone,
  closeModal,
}: PresetItemsModalProps) {
  const [items, setItems] = useState<PresetItem[]>(initialItems);
  const [query, setQuery] = useState("");
  const [drafts, setDrafts] = useState<Record<string, string>>({});
  const [busy, setBusy] = useState(false);

  const preset = presetIndex + 1;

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

  const commitDraft = (item: PresetItem) => {
    const draftKey = item.key;
    const raw = (drafts[draftKey] ?? "").trim();
    if (raw === String(item.value)) return;

    setDrafts((current) => {
      const next = { ...current };
      delete next[draftKey];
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

  const assigned = new Set(items.map((item) => item.key));
  const results = Object.keys(paramKinds)
    .filter(
      (key) =>
        !assigned.has(key) && (query === "" || key.includes(query.trim().toLowerCase())),
    )
    .slice(0, MAX_RESULTS);

  return (
    <ConfirmModal
      bAllowFullSize
      strTitle={`Preset ${preset} items`}
      strOKButtonText="Done"
      strCancelButtonText="Close"
      onCancel={closeModal}
      onOK={() => {
        onDone?.();
        closeModal?.();
      }}
    >
      <ScrollPanel>
        <PanelSectionRow>
          <TextField
            label="Search items"
            focusOnMount
            value={query}
            onChange={(event) => setQuery(event.currentTarget.value)}
          />
        </PanelSectionRow>
        {results.map((key) => (
          <PanelSectionRow key={key}>
            <ButtonItem
              layout="below"
              disabled={busy}
              description={helperText(key)}
              onClick={() => void run(() => addPresetItem(preset, key))}
            >
              {key}
            </ButtonItem>
          </PanelSectionRow>
        ))}
        {items.length > 0 && (
          <PanelSectionRow>
            <div className="DialogLabel">Assigned items</div>
          </PanelSectionRow>
        )}
        {items.map((item) => (
          <Fragment key={item.key}>
            <PanelSectionRow>
              {item.kind === "bool" ? (
                <ToggleField
                  label={item.key}
                  description={helperText(item.key)}
                  disabled={busy}
                  checked={item.value === true}
                  onChange={(value) => void run(() => setPresetItem(preset, item.key, value))}
                />
              ) : (
                <TextField
                  label={item.key}
                  description={`${helperText(item.key)} (e.g. ${hintFor(item.kind)})`}
                  disabled={busy}
                  value={drafts[item.key] ?? String(item.value)}
                  onChange={(event) =>
                    setDrafts((current) => ({ ...current, [item.key]: event.currentTarget.value }))
                  }
                  onBlur={() => commitDraft(item)}
                  onKeyDown={(event) => {
                    if (event.key === "Enter") commitDraft(item);
                  }}
                />
              )}
            </PanelSectionRow>
            <PanelSectionRow>
              <ButtonItem
                layout="below"
                bottomSeparator="none"
                disabled={busy}
                onClick={() => void run(() => removePresetItem(preset, item.key))}
              >
                {`Remove ${item.key}`}
              </ButtonItem>
            </PanelSectionRow>
          </Fragment>
        ))}
      </ScrollPanel>
    </ConfirmModal>
  );
}
