<template>
	<div class="home-feed" :class="{ 'home-feed-restored': hasPlayedEntrance }">
		<section class="home-hero">
			<div class="hero-bg">
				<div class="hero-gradient"></div>
				<div class="hero-grid"></div>
				<div class="hero-accent hero-accent-1"></div>
				<div class="hero-accent hero-accent-2"></div>
				<div class="hero-accent hero-accent-3"></div>
			</div>
			<div class="hero-inner">
				<div class="home-copy">
					<h1>热爱生活，从容面对</h1>
					<p class="home-summary">Success is not final. Failure is not fatal.<br>It is the courage to continue that counts.</p>
				</div>
				<div class="insight-panel portrait-panel" aria-hidden="true"></div>
			</div>
		</section>
		<div class="updates-column" :class="{ 'has-pinned': pinnedArticles.length }">
			<aside v-if="pinnedArticles.length" class="pinned-articles" aria-label="置顶">
				<h2 class="pinned-heading">置顶文章</h2>
				<ArticleItem title-tag="h3" :articleList="pinnedArticles" hide-views compact-pinned />
			</aside>
			<section v-if="latestArticles.length" class="latest-articles" aria-labelledby="latest-articles-title">
				<h2 id="latest-articles-title" class="latest-heading">最新文章</h2>
				<ArticleItem :articleList="latestArticles" title-tag="h3" hide-views />
			</section>
			<Pagination :getArticleList="getArticleList" :totalPage="totalPage" />
		</div>
	</div>
</template>

<script>
import ArticleItem from "@/components/article/ArticleItem";
import Pagination from "@/components/article/Pagination";
import { getArticleList } from "@/api/home";

export default {
	name: "BlogHome",
	components: { ArticleItem, Pagination },
	data() {
		return {
			articleList: [],
			totalPage: 0,
			getArticleListFinish: false,
			hasPlayedEntrance: false
		}
	},
	computed: {
		latestArticles() {
			return this.articleList.filter(article => !article.top)
		},
		pinnedArticles() {
			return this.articleList.filter(article => article.top)
		},
	},
	beforeRouteEnter(to, from, next) {
		next(vm => {
			vm.ensureArticleList()
		})
	},
	mounted() {
		this.ensureArticleList()
	},
	activated() {
		this.ensureArticleList()
	},
	deactivated() {
		this.hasPlayedEntrance = true
	},
	methods: {
		ensureArticleList() {
			if (!this.getArticleListFinish || this.articleList.length === 0) {
				this.getArticleList()
			}
		},
		getArticleList(pageNum) {
			getArticleList(pageNum).then(res => {
				if (res.code === 200) {
					this.articleList = res.data.list
					this.totalPage = res.data.totalPage
					this.getArticleListFinish = true
				} else {
					this.msgError(res.msg)
				}
			}).catch(() => {
				this.msgError("请求失败")
			})
		},
	}
}
</script>

<style scoped>
/* 仅包含「热爱生活，从容面对」，文案变更时由完整思源宋体兜底。 */
@font-face {
	font-family: "Noto Serif SC Home";
	font-style: normal;
	font-weight: 900;
	font-display: swap;
	src: url("../../assets/fonts/noto-serif-sc-home-title-900.woff2") format("woff2");
	unicode-range: U+4ECE, U+5BB9, U+5BF9, U+6D3B, U+70ED, U+7231, U+751F, U+9762, U+FF0C;
}

.home-feed {
	position: relative;
	isolation: isolate;
	width: 100%;
	padding: 0 0 96px;
	color: #0f172a;
	font-family: var(--site-body-font);
	background: #fff;
	overflow: hidden;
}

.home-hero {
	--hero-fade-tail: 48px;
	position: relative;
	z-index: 0;
	width: 100%;
	margin: 0 0 calc(-1 * var(--hero-fade-tail));
	padding-bottom: var(--hero-fade-tail);
	overflow: clip;
}

.hero-bg {
	position: absolute;
	inset: 0;
	z-index: 0;
	overflow: clip;
	pointer-events: none;
	mask-image: linear-gradient(
		180deg,
		#000 0%,
		#000 56%,
		rgba(0, 0, 0, .86) 66%,
		rgba(0, 0, 0, .56) 77%,
		rgba(0, 0, 0, .24) 88%,
		rgba(0, 0, 0, .06) 95%,
		transparent 100%
	);
}

.hero-gradient {
	position: absolute;
	inset: 0;
	background:
		linear-gradient(180deg, rgba(224, 242, 254, .96) 0%, rgba(240, 249, 255, .72) 64%, rgba(248, 250, 252, 0) 100%),
		linear-gradient(135deg, #e0f2fe 0%, #f0f9ff 35%, #f5f3ff 55%, #fdf4ff 75%, #fffbeb 100%);
}

.hero-grid {
	opacity: .45;
	position: absolute;
	inset: 0;
	background-image:
		linear-gradient(rgba(14, 165, 233, .06) 1px, transparent 1px),
		linear-gradient(90deg, rgba(14, 165, 233, .06) 1px, transparent 1px);
	background-size: 32px 32px;
}

.hero-accent {
	position: absolute;
	border: 1px solid rgba(14, 165, 233, .08);
	background: transparent;
}

.hero-accent-1 {
	top: -60px;
	left: 8%;
	width: 280px;
	height: 140px;
	transform: rotate(-10deg);
	animation: accentDrift 12s ease-in-out infinite alternate;
}

.hero-accent-2 {
	bottom: -40px;
	right: 18%;
	width: 200px;
	height: 110px;
	border-color: rgba(139, 92, 246, .08);
	transform: rotate(14deg);
	animation: accentDrift 12s ease-in-out 4s infinite alternate;
}

.hero-accent-3 {
	top: 30%;
	right: 40%;
	width: 160px;
	height: 88px;
	border-color: rgba(56, 189, 248, .08);
	transform: rotate(20deg);
	animation: accentDrift 12s ease-in-out 8s infinite alternate;
}

@keyframes accentDrift {
	0% { transform: translate(0, 0); }
	50% { transform: translate(16px, -10px); }
	100% { transform: translate(-10px, 14px); }
}

.hero-inner {
	position: relative;
	z-index: 1;
	display: grid;
	grid-template-columns: minmax(0, 1fr) auto;
	align-items: center;
	gap: 32px;
	min-height: 258px;
	width: min(1280px, calc(100% - 12vw));
	margin: 0 auto;
	padding: 14px 0;
}

.home-copy h1 {
	margin: 0;
	padding-bottom: .12em;
	color: #020617;
	font-family: "Noto Serif SC Home", "Noto Serif SC", serif;
	font-size: clamp(36px, 4vw, 56px);
	font-weight: 900;
	line-height: 1.08;
	letter-spacing: 0;
	white-space: normal;
	animation: fadeSlideIn .7s ease both;
	background: linear-gradient(135deg, #0f172a 0%, #0284c7 60%, #8b5cf6 100%);
	-webkit-background-clip: text;
	background-clip: text;
	-webkit-text-fill-color: transparent;
}

@keyframes fadeSlideIn {
	from {
		opacity: 0;
		transform: translateY(16px);
	}
	to {
		opacity: 1;
		transform: translateY(0);
	}
}

.home-summary {
	max-width: 560px;
	margin: 16px 0 0;
	color: #475569;
	font-size: 16px;
	font-weight: 500;
	line-height: 1.75;
	letter-spacing: 0;
	animation: fadeSlideIn .7s ease .24s both;
}

.home-feed-restored .home-copy h1,
.home-feed-restored .home-summary,
.home-feed-restored .updates-column {
	animation: none;
}

.insight-panel {
	position: relative;
	width: clamp(160px, 18vw, 230px);
	aspect-ratio: 1 / 1;
	pointer-events: none;
}

.portrait-panel {
	overflow: visible;
	border-radius: 0;
	opacity: 1;
	background: none;
	box-shadow: none;
	animation: portraitFloat 8s ease-in-out .5s infinite;
}

@media (min-width: 768px) {
	.portrait-panel {
		background: url('../../assets/img/hero/lpxz-neon-lines.png') center / contain no-repeat;
		background-image: image-set(
			url('../../assets/img/hero/lpxz-neon-lines-320.webp') 1x,
			url('../../assets/img/hero/lpxz-neon-lines-640.webp') 2x
		);
		filter: saturate(1.02) contrast(1.03) brightness(1.01);
	}
}

@keyframes portraitFloat {
	0%, 100% { transform: translate3d(0, 0, 0); }
	50% { transform: translate3d(0, 8px, 0); }
}

.updates-column {
	position: relative;
	z-index: 1;
	scroll-margin-top: 72px;
	display: grid;
	grid-template-columns: minmax(0, 1fr);
	align-items: start;
	width: min(1280px, calc(100% - 12vw));
	margin: 32px auto 0;
	animation: feedSlideIn .6s ease .6s both;
}

.updates-column:not(.has-pinned) {
	max-width: 840px;
}

.latest-articles :deep(.article-update:first-child) {
	padding-top: 0;
}

.latest-heading {
	margin: 0 0 19px;
	padding-left: 10px;
	border-left: 4px solid #0784cb;
	color: #182e46;
	font-size: 17px;
	font-weight: 700;
	line-height: 1.5;
}

.pinned-articles {
	min-width: 0;
	padding: 4px 24px;
	border-radius: 12px;
	background: #f1f8ff;
	border: 1px solid #dcecf9;
}

.pinned-heading {
	display: none;
	margin: 0 0 14px;
	font-size: 14px;
	color: var(--site-link);
}

.pinned-articles :deep(.article-update:last-child) {
	border-bottom: 0;
}

@media screen and (min-width: 961px) {
	.updates-column.has-pinned {
		grid-template-columns: minmax(0, 1fr) clamp(280px, 25vw, 340px);
		column-gap: clamp(32px, 4vw, 56px);
	}

	.pinned-articles {
		grid-area: 1 / 2 / span 2;
		padding: 22px;
	}

	.pinned-heading {
		display: block;
	}

	.pinned-articles :deep(.article-update:first-child) {
		padding-top: 0;
	}

	.pinned-articles :deep(.article-update:last-child) {
		padding-bottom: 0;
	}

	.pinned-articles :deep(.feed-title) {
		font-size: 22px;
	}

	.latest-articles :deep(.feed-title) {
		font-size: clamp(24px, 2vw, 27px);
	}
}

@media screen and (max-width: 960px) {
	.pinned-articles {
		padding-inline: 16px;
	}

	.pinned-articles + .latest-articles {
		margin-top: 16px;
	}
}

@keyframes feedSlideIn {
	from {
		opacity: 0;
		transform: translateY(24px);
	}
	to {
		opacity: 1;
		transform: translateY(0);
	}
}

@media screen and (max-width: 767px) {
	.home-feed {
		padding: 0 0 64px;
	}

	.home-hero {
		--hero-fade-tail: 36px;
	}

	.hero-inner {
		display: block;
		min-height: auto;
		width: auto;
		padding: 28px 20px;
	}

	.hero-accent {
		display: none;
	}

	.home-copy h1 {
		font-size: clamp(24px, 7.7vw, 38px);
		line-height: 1.12;
		white-space: normal;
	}

	.home-summary {
		font-size: 15px;
		line-height: 1.7;
	}

	.insight-panel {
		display: none;
	}

	.updates-column {
		width: calc(100% - 40px);
		margin-top: 28px;
	}
}

@media screen and (min-width: 768px) and (max-width: 960px) {
	.hero-inner {
		min-height: 260px;
	}
}
@media (prefers-reduced-motion: reduce) {
	.hero-accent,
	.portrait-panel,
	.home-copy h1,
	.home-summary,
	.updates-column {
		animation: none;
	}
}
</style>
