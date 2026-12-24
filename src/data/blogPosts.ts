export interface BlogPost {
	platform: string;
	label: string;
	title: string;
	url: string;
}

// 新しい記事を先頭に追加
export const blogPosts: BlogPost[] = [
	{
		platform: "note",
		label: "note",
		title: "パソコンが割れた話",
		url: "https://note.com/aaaaarsuka/n/nd774e2d8c778",
	},{
		platform: "note",
		label: "note",
		title: "大学へ",
		url: "https://note.com/aaaaarsuka/n/n9436f7a91a30",
	},{
		platform: "qiita",
		label: "qiita",
		title: "楕円曲線暗号の実装",
		url: "https://qiita.com/ara5uka/items/ff7202603dfd27979f8b",
	}

];
