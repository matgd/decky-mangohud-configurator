import { ButtonItem, DropdownItem, PanelSection, PanelSectionRow, ToggleField, showModal } from "@decky/ui";
import { definePlugin, toaster } from "@decky/api";
import { Fragment, useEffect, useState, type ReactNode } from "react";
import { FaChartLine } from "react-icons/fa";
import { AddItemsModal, EditItemsModal } from "./PresetItemsModal";
import { getState, setPreset, setPresetTemplate } from "./api";
import {
  applyChange,
  selectTemplate,
  togglePreset,
  type PluginState,
  type PresetItem,
} from "./state";

function Content() {
  const [state, setState] = useState<PluginState>();

  const report = (title: string, caught: unknown) =>
    toaster.toast({ title, body: String(caught) });

  const refresh = async () => {
    try {
      setState(await getState());
    } catch (caught) {
      report("Failed to read MangoHud config", caught);
    }
  };

  const update = async (next: PluginState, invoke: () => Promise<void>) => {
    if (!state) return;
    const previous = state;
    setState(next);
    const outcome = await applyChange(previous, invoke, getState);
    setState(outcome.state);
    if (!outcome.ok) {
      report("MangoHud config change failed", outcome.error);
    }
  };

  const openModal = (element: ReactNode) => {
    showModal(element, undefined, { bNeverPopOut: true });
  };

  const openAddItems = (index: number, items: PresetItem[]) => {
    if (!state) return;
    openModal(
      <AddItemsModal
        presetIndex={index}
        initialItems={items}
        paramKinds={state.param_kinds}
        onDone={refresh}
      />,
    );
  };

  const openEditItems = (index: number, items: PresetItem[]) => {
    openModal(<EditItemsModal presetIndex={index} initialItems={items} onDone={refresh} />);
  };

  useEffect(() => {
    refresh();
  }, []);

  return (
    <PanelSection>
      {state?.presets.map((preset, index) => (
        <Fragment key={index}>
          <PanelSectionRow>
            <ToggleField
              label={`Preset ${index + 1}`}
              checked={preset.enabled}
              onChange={(value) =>
                update(togglePreset(state, index + 1, value), () => setPreset(index + 1, value))
              }
            />
          </PanelSectionRow>
          {preset.enabled && (
            <>
              <PanelSectionRow>
                <DropdownItem
                  label="Base template"
                  layout="below"
                  rgOptions={[
                    { label: "None", data: "None" },
                    ...state.templates.map((template) => ({ label: template, data: template })),
                  ]}
                  selectedOption={preset.template ?? "None"}
                  onChange={(option) =>
                    update(
                      selectTemplate(state, index + 1, String(option.data)),
                      () => setPresetTemplate(index + 1, String(option.data)),
                    )
                  }
                />
              </PanelSectionRow>
              <PanelSectionRow>
                <ButtonItem
                  layout="below"
                  onClick={() => openAddItems(index, preset.items)}
                >
                  Add items…
                </ButtonItem>
              </PanelSectionRow>
              <PanelSectionRow>
                <ButtonItem
                  layout="below"
                  onClick={() => openEditItems(index, preset.items)}
                >
                  Edit items…
                </ButtonItem>
              </PanelSectionRow>
            </>
          )}
        </Fragment>
      ))}
    </PanelSection>
  );
}

export default definePlugin(() => {
  return {
    name: "MangoHud Configurator",
    titleView: <>MangoHud Configurator</>,
    content: <Content />,
    icon: <FaChartLine />,
    onDismount() {},
  };
});
