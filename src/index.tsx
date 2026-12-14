import { PanelSection, PanelSectionRow, ToggleField } from "@decky/ui";
import { definePlugin, toaster } from "@decky/api";
import { useEffect, useState } from "react";
import { FaChartLine } from "react-icons/fa";
import { getState, setConfig, setPreset } from "./api";
import { applyChange, toggleConfig, togglePreset, type PluginState } from "./state";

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
        state.presets.map((enabled, index) => (
          <PanelSectionRow key={index}>
            <ToggleField
              label={`Preset ${index + 1}`}
              checked={enabled}
              onChange={(value) =>
                update(togglePreset(state, index + 1, value), () => setPreset(index + 1, value))
              }
            />
          </PanelSectionRow>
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
