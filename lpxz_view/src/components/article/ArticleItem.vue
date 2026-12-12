<template>
	<div class="article-feed" :class="{ 'compact-pinned': compactPinned }">
		<article class="article-update" v-for="item in articleList" :key="item.id">
			<span v-if="compactPinned" class="pinned-label compact-label" aria-hidden="true">置顶</span>
			<component :is="titleTag" class="feed-title">
				<button v-if="item.privacy" type="button" @click="toArticle(item)">{{ item.title }}</button>
				<router-link v-else :to="`/article/${item.id}`">{{ item.title }}</router-link>
			</component>
			<div class="feed-meta">
				<time :datetime="dateFormat(item.gmtCreate, 'YYYY-MM-DD')">
					{{ dateFormat(item.gmtCreate, 'YYYY-MM-DD') }}
				</time>
				<router-link v-if="item.category && item.category.name && $route.name !== 'category'"
					:to="{ name: 'category', params: { name: item.category.name } }">
					{{ item.category.name }}
				</router-link>
				<span v-if="item.top && !compactPinned" class="pinned-label">置顶</span>
				<span v-if="!hideViews">{{ item.views }} 次浏览</span>
			</div>
			<div v-if="item.description" class="article-description typo"
				v-body-font="$route.name === 'home' ? item.description : null" v-html="item.description" />
			<div class="article-tags" v-if="item.tags && item.tags.length">
				<router-link v-for="tag in item.tags" :key="tag.name"
					:to="{ name: 'tag', params: { name: tag.name } }" class="tag-link">
					{{ tag.name }}
				</router-link>
			</div>
		</article>
	</div>
</template>

<script>
import { dateFormat } from "@/util/dateTimeFormatUtils";
import bodyFont from "@/util/body-font";

export default {
	name: "articleItem",
	directives: { bodyFont },
	props: {
		articleList: {
			type: Array,
			required: true
		},
		titleTag: { type: String, default: 'h2' },
		hideViews: Boolean,
		compactPinned: Boolean
	},
	methods: {
		toArticle(article) {
			this.$store.dispatch('goArticlePage', article)
		},
		dateFormat: dateFormat
	}
}
</script>

<style scoped>
.article-update {
	min-width: 0;
	padding: 24px 0;
	border-bottom: 1px solid #e2e8f0;
}

.feed-title {
	margin: 0;
	font-family: "Noto Serif SC", serif;
	font-size: 24px;
	font-weight: 700;
	line-height: 1.4;
	overflow-wrap: anywhere;
}

.feed-title a,
.feed-title button {
	color: #0f172a;
}

.feed-title button {
	display: inline;
	padding: 0;
	border: 0;
	background: none;
	font: inherit;
	text-align: left;
	cursor: pointer;
}

.feed-title a:hover,
.feed-title button:hover {
	color: var(--site-link);
	text-decoration: underline;
}

.feed-meta,
.article-tags {
	display: flex;
	flex-wrap: wrap;
	align-items: baseline;
	gap: 4px 12px;
	margin-top: 8px;
	color: #475569;
	font-size: 13px;
	line-height: 1.55;
	overflow-wrap: anywhere;
}

.feed-meta a,
.article-tags a {
	color: var(--site-link);
}

.feed-meta a:hover,
.article-tags a:hover {
	text-decoration: underline;
}

.pinned-label {
	padding: 0 6px;
	border-radius: 4px;
	background: #fff1f2;
	color: #9f1239;
}

.compact-label {
	display: none;
}

.article-description {
	display: -webkit-box;
	overflow: hidden;
	margin-top: 8px;
	color: #334155;
	font-size: 16px;
	line-height: 1.65;
	overflow-wrap: anywhere;
	-webkit-box-orient: vertical;
	-webkit-line-clamp: 3;
}

.article-description :deep(p) {
	margin: 0;
}

.article-description :deep(pre),
.article-description :deep(table),
.article-description :deep(img) {
	display: none;
}

.tag-link {
	padding: 3px 8px;
	border-radius: 5px;
	background: #eef6fc;
	overflow-wrap: anywhere;
}

.tag-link:is(:hover, :focus-visible) {
	background: #dcefff;
}

.tag-link::before {
	content: "#";
}

@media (max-width: 960px) {
	.compact-pinned .article-update {
		display: grid;
		grid-template-columns: auto minmax(0, 1fr);
		align-items: baseline;
		gap: 8px;
		padding-block: 0;
	}

	.compact-pinned .compact-label {
		display: inline;
		font-size: 0.75rem;
		line-height: 1.6;
		white-space: nowrap;
	}

	.compact-pinned .feed-title {
		font-family: inherit;
		font-size: 0.9375rem;
	}

	.compact-pinned .feed-title :is(a, button) {
		display: inline-flex;
		align-items: center;
		min-block-size: 44px;
		max-inline-size: 100%;
	}

	.compact-pinned :is(.feed-meta, .article-description, .article-tags) {
		display: none;
	}
}

@media (max-width: 767px) {
	.article-update {
		padding: 20px 0;
	}

	.feed-title {
		font-size: 20px;
	}
}
</style>
