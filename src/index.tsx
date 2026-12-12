import { PanelSection, PanelSectionRow, ToggleField } from "@decky/ui";
import { callable, definePlugin, toaster } from "@decky/api";
import { useEffect, useState } from "react";
import { FaChartLine } from "react-icons/fa";

type PluginState = {
  configExists: boolean;
  presets: boolean[];
};

const getState = callable<[], PluginState>("get_state");
const setConfig = callable<[enabled: boolean], void>("set_config");
const setPreset = callable<[preset: number, enabled: boolean], void>("set_preset");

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

  const update = async (next: PluginState, action: () => Promise<void>) => {
    if (!state) return;
    const previous = state;
    setState(next);
    try {
      await action();
      setState(await getState());
    } catch (caught) {
      setState(previous);
      report("MangoHud config change failed", caught);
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
          checked={state?.configExists ?? false}
          onChange={(enabled) =>
            state && update({ ...state, configExists: enabled }, () => setConfig(enabled))
          }
        />
      </PanelSectionRow>
      {state?.configExists &&
        state.presets.map((enabled, index) => (
          <PanelSectionRow key={index}>
            <ToggleField
              label={`Preset ${index + 1}`}
              checked={enabled}
              onChange={(value) =>
                update(
                  {
                    ...state,
                    presets: state.presets.map((current, i) => (i === index ? value : current)),
                  },
                  () => setPreset(index + 1, value),
                )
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
