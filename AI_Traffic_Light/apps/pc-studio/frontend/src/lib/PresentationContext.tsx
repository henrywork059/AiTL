import { createContext, useContext, useEffect, useState, type ReactNode } from "react";

export type AudienceLanguage = "en" | "zh-Hant";
const ZH: Record<string, string> = {
  "Schematic positions · dashed lines are configured links · drag to rotate, right-drag to pan, scroll to zoom. Signals show prototype phases where available.": "示意位置 · 虛線代表已設定的連線 · 拖曳旋轉、右鍵拖曳平移、滾動縮放。燈號顯示可用的原型階段。",
  "A count has little meaning without a defined location.": "未定義位置的計數難以解讀。",
  "Align waiting, crossing and counting regions with the camera view.": "將等候、過路及計數區域對齊相機畫面。",
  "Makes the observation area explicit and editable.": "清楚顯示並允許編輯觀測範圍。",
  "Changing timings must preserve protected transitions.": "調整時間時必須保留受保護的轉換。",
  "Configure bounded timings for the existing simulated signal phases.": "為現有模擬燈號階段設定時間界限。",
  "Keeps timing constraints visible to operators.": "讓操作員看見時間限制。",
  "A camera must be associated with the correct junction.": "相機必須與正確的路口相關聯。",
  "Assign saved camera sources and an optional primary source.": "指定已儲存的相機來源及可選的主要來源。",
  "Keeps source ownership explicit.": "清楚標示來源所屬路口。",
  "Repeated detections can inflate traffic counts.": "重複偵測可能令交通數量偏高。",
  "Record a tracked crossing of a configured counting line.": "記錄追蹤物件越過指定計數線的事件。",
  "Separates passage events from sampled occupancy.": "區分通行事件與抽樣佔用量。",
  "Waiting time requires a start and an end.": "等候時間需要開始及結束記錄。",
  "Record region entry and completed exit dwell for tracked objects.": "記錄追蹤物件進入區域及完成離開時的停留時間。",
  "Makes completed waiting visits available for review.": "讓已完成的等候記錄可供檢視。",
  "Opposing approaches need distinct camera mappings.": "相對方向需要獨立相機對應。",
  "Save crosswalks with independently assigned camera sources.": "儲存行人過路處及各自指定的相機來源。",
  "Supports inspection of each configured side.": "支援檢視各個已設定的方向。",
  "A model deployment package would need consistent metadata.": "模型部署套件需要一致的中繼資料。",
  "Runtime package export is listed for later development.": "執行套件匯出已列入日後開發。",
  "Potential benefit remains unvalidated.": "潛在效益仍待驗證。",
  "Operation": "操作", "Configuration": "設定", "Engineering": "工程",
  "Network": "路網", "Analytics": "數據分析", "Technology": "技術", "Evidence": "證據",
  "Network builder": "路網建構", "Devices": "裝置", "Control setup": "控制設定", "System settings": "系統設定",
  "Intelligence": "智能分析", "Architecture": "系統架構", "Research Lab": "研究實驗室", "Diagnostics & Safety": "診斷與安全",
  "Presentation View": "展示模式", "Exit presentation": "退出展示模式", "Language": "語言",
  "Simulation tools": "模擬工具", "Source unknown": "來源未知", "Simulation paused": "模擬已暫停", "Simulation": "模擬", "Receiver mode": "接收模式",
  "Simulation only · Physical outputs unavailable": "僅限模擬 · 實體輸出不可用",
  "overview": "總覽", "intelligence": "智能分析", "perception": "感知", "cooperation": "協作",
  "Plan": "俯視", "Tilt": "傾斜", "Fit": "全部顯示", "Focus": "聚焦", "Logical links": "邏輯連線",
  "Junction": "路口", "Select junction": "選擇路口", "Observation unavailable": "觀測資料不可用",
  "Junction inspection": "路口檢視", "Select a junction on the map.": "請在地圖上選擇路口。",
  "Source": "來源", "Prototype phase": "原型燈號階段", "Vehicle demand": "車輛需求",
  "Pedestrian demand": "行人需求", "Decision": "決策", "Unavailable": "不可用",
  "Assigned sources": "已指定來源", "No sources assigned.": "尚未指定來源。",
  "Vision": "視覺影像", "Configure": "設定", "Assigned camera preview · read-only": "已指定相機預覽 · 唯讀",
  "Collapse": "收合", "Search junctions": "搜尋路口", "Camera and warning status unavailable or stale.": "相機及警告狀態不可用或已過時。",
  "Pin to map": "固定於地圖", "Expand": "展開", "Close": "關閉",
  "Phase is a prototype controller display. Physical signal feedback is unavailable.": "燈號階段來自原型控制器。實體燈號回饋不可用。",
  "Configured links do not establish live cooperation.": "已設定的連線並不代表即時協作。",
  "Refresh": "更新", "Network unavailable": "路網資料不可用", "Overview connected": "總覽已連線", "Overview unavailable": "總覽不可用",
  "Significant observations": "重要觀測", "This view": "目前檢視",
  "Feature gallery": "技術功能", "Technology gallery": "技術功能", "Problem": "問題", "Approach": "方法", "Benefit": "效益",
  "Implemented": "已實作", "Foundation": "基礎功能", "Simulation only": "僅限模擬", "Planned": "規劃中",
  "Inspect capability": "檢視功能", "Open network": "開啟路網",
  "Stored evidence": "已儲存證據", "Executed simulation · prototype": "已執行模擬 · 原型",
  "Run": "執行編號", "Created": "建立時間", "Duration": "時長", "Seed": "隨機種子", "Density": "密度",
  "Sample interval": "取樣間隔", "Method": "方法", "Scope": "範圍", "Recorded waiting distributions": "已記錄的等候分布",
  "Export stored evidence": "匯出已儲存證據", "Recorded network metrics": "已記錄的路網指標",
  "Traffic": "交通", "Efficiency": "效率", "Reliability": "可靠性",
  "Presentation guide": "展示指引", "Network overview": "路網總覽", "Inspect source": "檢視來源",
  "Explore technology": "探索技術", "Review evidence": "檢視證據",
  "Select a physical or simulated junction and inspect its source and freshness.": "選擇實體或模擬路口，檢視來源及資料時效。",
  "Open Vision to inspect the assigned camera. Availability depends on the source.": "開啟視覺影像以檢視指定相機。可用性取決於來源。",
  "Explain the problem, approach and intended benefit of a feature.": "說明功能所處理的問題、方法及預期效益。",
  "Review a stored simulation and its assumptions. Field validation remains unverified.": "檢視已儲存的模擬及其假設。實地驗證仍待確認。",
  "Presentation could not enter full screen. The presentation layout remains active.": "無法進入全螢幕。展示版面仍然有效。",
  "Receive device frame": "接收裝置影像", "Preview latest frame": "預覽最新影像",
  "Run detection on frame": "影像物件偵測", "Track detections across frames": "跨影格追蹤",
  "Edit camera-aligned traffic regions": "編輯相機交通區域", "Configure ranked signal scenarios": "設定燈號情境優先次序",
  "Configure normal signal timing": "設定正常燈號時間", "Configure junction topology (advanced)": "設定路口拓撲",
  "Assign cameras to junctions": "指定路口相機", "Count unique directional passages": "計算方向通行事件",
  "Track region entry, exit, and dwell": "追蹤區域進出及停留", "Compare Fixed and Adaptive simulation": "比較固定及自適應模擬",
  "Configure two-sided crosswalks": "設定雙側行人過路處", "Export runtime package": "匯出執行套件",
  "Road users can be missed by manual observation.": "人手觀察可能遺漏道路使用者。",
  "Detect objects in the current camera frame using the loaded model.": "使用已載入模型偵測目前影格中的物件。",
  "Provides inspectable observations for the prototype.": "為原型提供可檢視的觀測資料。",
  "A frame alone cannot describe movement.": "單一影格無法描述移動。",
  "Associate detections across nearby frames with short-lived track IDs.": "以短期追蹤編號連結相鄰影格的偵測。",
  "Supports passage and dwell events when tracks persist.": "追蹤持續時可支援通行及停留事件。",
  "Fixed timings cannot respond to changing demand.": "固定時間無法回應需求變化。",
  "Evaluate ranked scenarios against bounded timing rules and guards.": "根據時間限制及保護條件評估排序情境。",
  "Makes prototype timing decisions inspectable.": "讓原型的時間決策可供檢視。",
  "Multiple junctions need an explicit topology.": "多個路口需要明確的拓撲。",
  "Configure junction positions and directed logical links.": "設定路口位置及有方向的邏輯連線。",
  "Makes relationships visible without assuming connected roads.": "呈現路口關係並保留獨立道路。",
  "A comparison needs consistent starting conditions.": "比較需要一致的起始條件。",
  "Run isolated fixed and adaptive prototype simulations with shared settings.": "以相同設定執行獨立的固定及自適應原型模擬。",
  "Provides a reproducible comparison within the simulator's limits.": "在模擬器限制內提供可重現的比較。",
};

type Presentation = { active: boolean; language: AudienceLanguage; setLanguage: (language: AudienceLanguage) => void;
  toggle: () => void; notice: string | null; t: (text: string) => string };
const Context = createContext<Presentation>({ active: false, language: "en", setLanguage: () => {}, toggle: () => {}, notice: null, t: s => s });
export const usePresentation = () => useContext(Context);
export function PresentationProvider({ children }: { children: ReactNode }) {
  const [active, setActive] = useState(false);
  const [language, setLanguage] = useState<AudienceLanguage>("en");
  const [notice, setNotice] = useState<string | null>(null);
  useEffect(() => {
    const changed = () => { if (!document.fullscreenElement) { setActive(false); setLanguage("en"); setNotice(null); } };
    document.addEventListener("fullscreenchange", changed);
    return () => document.removeEventListener("fullscreenchange", changed);
  }, []);
  function toggle() {
    setNotice(null);
    if (active) {
      setActive(false); setLanguage("en");
      if (document.fullscreenElement) void document.exitFullscreen().catch(() => {});
      return;
    }
    setActive(true);
    if (document.documentElement.requestFullscreen) {
      void document.documentElement.requestFullscreen().catch(() => setNotice("Presentation could not enter full screen. The presentation layout remains active."));
    } else setNotice("Presentation could not enter full screen. The presentation layout remains active.");
  }
  const t = (text: string) => language === "zh-Hant" ? ZH[text] ?? text : text;
  return <Context.Provider value={{ active, language, setLanguage, toggle, notice, t }}>
    <div className={active ? "mesh-presentation" : ""}>{children}</div>
  </Context.Provider>;
}
