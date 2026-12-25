// The public demo's engine: the same Python rules, conversation and dossier code, run inside this browser tab.
import { loadPyodide } from "./pyodide/pyodide.mjs";

const ready = (async () => {
  const py = await loadPyodide({ indexURL: new URL("./pyodide/", import.meta.url).href });
  const zip = await (await fetch("engine.zip")).arrayBuffer();
  py.unpackArchive(zip, "zip", { extractDir: "/home/pyodide" });
  const api = py.pyimport("app.webapi");
  postMessage({ ready: true });
  return api;
})();
ready.catch((e) => postMessage({ failed: String(e).slice(0, 300) }));

onmessage = async ({ data }) => {
  const api = await ready;
  try {
    postMessage({ id: data.id, value: JSON.parse(api.call(data.name, JSON.stringify(data.args))) });
  } catch (e) {
    postMessage({ id: data.id, error: String(e).trim().split("\n").pop().slice(0, 200) });
  }
};
