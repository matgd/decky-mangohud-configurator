import { ButtonItem, ConfirmModal, PanelSection, PanelSectionRow, showModal, staticClasses } from "@decky/ui";
import { callable, definePlugin, toaster } from "@decky/api";
import { useEffect, useState } from "react";
import { FaChartLine } from "react-icons/fa";

type ConfigState = {
  path: string;
  exists: boolean;
};

const getConfig = callable<[], ConfigState>("get_config");
const createConfig = callable<[], void>("create_config");
const deleteConfig = callable<[], void>("delete_config");

function Content() {
  const [config, setConfig] = useState<ConfigState>();
  const [readFailed, setReadFailed] = useState(false);

  const refresh = async () => {
    try {
      setConfig(await getConfig());
      setReadFailed(false);
    } catch (caught) {
      setReadFailed(true);
    }
  };

  const run = async (action: () => Promise<void>) => {
    try {
      await action();
      await refresh();
    } catch (caught) {
      toaster.toast({ title: "MangoHud config change failed", body: String(caught) });
    }
  };

  const confirmDelete = () => {
    showModal(
      <ConfirmModal
        bDestructiveWarning
        strTitle="Delete MangoHud config"
        strDescription={`Delete ${config?.path}? MangoHud will fall back to its defaults.`}
        strOKButtonText="Delete"
        onOK={() => run(deleteConfig)}
      />,
    );
  };

  useEffect(() => {
    refresh();
  }, []);

  const status = readFailed
    ? { text: "Could not read MangoHud config", color: "#e74c3c" }
    : !config
      ? { text: "Checking...", color: undefined }
      : config.exists
        ? { text: "MangoHud config found", color: "#2ecc71" }
        : { text: "MangoHud config not found", color: "#e74c3c" };

  return (
    <PanelSection title="MangoHud config">
      <PanelSectionRow>
        <div className={staticClasses.Text} style={{ color: status.color }}>
          {status.text}
        </div>
      </PanelSectionRow>
      {config && (
        <PanelSectionRow>
          <ButtonItem
            layout="below"
            onClick={config.exists ? confirmDelete : () => run(createConfig)}
          >
            {config.exists ? "Delete config" : "Create config"}
          </ButtonItem>
        </PanelSectionRow>
      )}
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
