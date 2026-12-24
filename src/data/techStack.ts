export interface TechItem {
	name: string;
	icon: string;
}

export interface TechCategory {
	label: string;
	items: TechItem[];
}

// 使える/学んでる技術。カテゴリ・項目とも自由に追加
export const techStack: TechCategory[] = [
	{
		label: "言語",
		items: [
			{ name: "Python", icon: "python" },
			{ name: "Java", icon: "Java" },
			{ name: "HTML", icon: "/icons/html5.svg" },
			{ name: "CSS", icon: "/icons/css-transparent.png" },
		],
	},
	{
		label: "AI",
		items: [
			{ name: "SakanaAI", icon: "/icons/sakanaai.svg" },
			{ name: "claude", icon: "claude" },
			{ name: "claude code", icon: "claudeCode" },
			{ name: "Gemini", icon: "googleGemini" },
		],
	},
	{
		label: "開発環境",
		items: [
			{ name: "vscode", icon: "/icons/vscode.svg" },
		],
	},
];
