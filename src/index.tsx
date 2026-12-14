import { DropdownItem, PanelSection, PanelSectionRow, ToggleField } from "@decky/ui";
import { definePlugin, toaster } from "@decky/api";
import { Fragment, useEffect, useState } from "react";
import { FaChartLine } from "react-icons/fa";
import { getState, setConfig, setPreset, setPresetTemplate } from "./api";
import {
  applyChange,
  selectTemplate,
  toggleConfig,
  togglePreset,
  type PluginState,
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

  useEffect(() => {
    refresh();
  }, []);

  return (
    <PanelSection>
      <PanelSectionRow>
        <ToggleField
          label="MAIN TOGGLE"
          checked={state?.config_exists ?? false}
          onChange={(enabled) =>
            state && update(toggleConfig(state, enabled), () => setConfig(enabled))
          }
        />
      </PanelSectionRow>
      {state?.config_exists &&
        state.presets.map((preset, index) => (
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
