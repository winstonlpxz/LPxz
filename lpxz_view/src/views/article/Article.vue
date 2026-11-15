<template>
	<div v-if="article" class="article-page">
		<div class="article-header">
			<div class="article-header-inner">
				<button class="article-back-btn" type="button" @click="goBack" title="返回上一页">
					<i class="angle left icon"></i>
					<span>返回</span>
				</button>
				<div class="article-title-row">
					<h1 class="article-title">{{ article.title }}</h1>
					<div class="article-badge" v-if="article.top">
						<i class="star icon"></i>置顶
					</div>
				</div>
				<div class="article-meta">
				<span class="meta-item">
					<i class="calendar icon" aria-hidden="true"></i>{{ dateFormat(article.gmtCreate, 'YYYY-MM-DD') }}
				</span>
				<span class="meta-item">
					<i class="eye icon" aria-hidden="true"></i>{{ article.views }}
				</span>
				<span class="meta-item">
					<i class="pencil alternate icon" aria-hidden="true"></i>{{ article.words }} 字
				</span>
				<span class="meta-item">
					<i class="clock icon" aria-hidden="true"></i>{{ article.readTime }} min
				</span>
				<button class="meta-item meta-toggle" @click.prevent="bigFontSize = !bigFontSize"
					:aria-label="bigFontSize ? '恢复默认字体大小' : '切换为大字号'" :aria-pressed="bigFontSize">
					<i class="font icon" aria-hidden="true"></i>
				</button>
				</div>
				<router-link :to="`/category/${article.category.name}`" class="article-category"
					v-if="article.category">
					<i class="folder open icon"></i>{{ article.category.name }}
				</router-link>
			</div>
		</div>

		<div class="article-content-row" :class="{ 'no-toc': !hasToc }">
			<div class="article-toc" v-if="hasToc">
				<Tocbot />
			</div>
			<div class="article-body">
				<div class="typo js-toc-content m-padded-tb-small match-braces rainbow-braces" id="content" ref="content"
					v-viewer v-body-font="article.content" :class="{ 'm-big-fontsize': bigFontSize }"
					v-html="article.content"></div>

				<div class="article-appreciation" v-if="article.appreciation">
					<el-popover placement="top" width="220" trigger="click">
						<div class="appreciation-inner">
							<div class="appreciation-hint">一毛是鼓励</div>
							<img :src="$store.state.siteInfo.reward" alt="" class="appreciation-reward-img">
							<div class="appreciation-hint">一块是真爱</div>
						</div>
						<template v-slot:reference>
							<button class="appreciation-btn">赞赏</button>
						</template>
					</el-popover>
				</div>

				<div class="article-divider-end"></div>

				<div class="article-tags" v-if="article.tags && article.tags.length">
					<router-link :to="`/tag/${tag.name}`" class="article-tag-pill"
						v-for="(tag, index) in article.tags" :key="index">{{ tag.name }}</router-link>
				</div>
			</div>
		</div>

		<div class="article-support-row" :class="{ 'no-toc': !hasToc }">
			<div class="article-support-body">
				<div class="article-info">
					<ul>
						<li>作者：{{ $store.state.introduction.name }}
							<router-link to="/about">（联系作者）</router-link>
						</li>
						<li>发表时间：{{ dateFormat(article.gmtCreate, 'YYYY-MM-DD HH:mm') }}</li>
						<li>最后修改：{{ dateFormat(article.gmtModified, 'YYYY-MM-DD HH:mm') }}</li>
						<li>本站点采用<a href="https://creativecommons.org/licenses/by/4.0/" target="_blank"> 署名 4.0 国际 (CC BY 4.0)
							</a>创作共享协议。可自由转载、引用，并且允许商业性使用。但需署名作者且注明文章出处。</li>
					</ul>
				</div>

				<div class="article-comments">
					<CommentList :page="0" :articleId="articleId" v-if="article.commentEnabled" />
					<h3 class="comments-closed" v-else>评论已关闭</h3>
				</div>
			</div>
			<div class="article-support-spacer" v-if="hasToc"></div>
		</div>
	</div>
	<section v-else-if="locked" class="article-access">
		<h1>文章受密码保护</h1>
		<button type="button" class="ui button" @click="$store.dispatch('openArticlePassword', articleId)">输入密码</button>
	</section>
	<p v-else-if="loadError" class="article-access" role="status">{{ loadError }}</p>
</template>

<script>
import { defineAsyncComponent } from 'vue'
import { getArticleById } from "@/api/article"
import Tocbot from "@/components/sidebar/Tocbot"
import { mapState } from "vuex"
import { SET_FOCUS_MODE, SET_IS_ARTICLE_RENDER_COMPLETE } from '@/store/mutations-types'
import { dateFormat } from "@/util/dateTimeFormatUtils"
import { enhanceArticle } from '@/plugins/article-media'
import { getArticleToken, removeArticleToken } from '@/util/localStorageToken'
import bodyFont from '@/util/body-font'
import viewer from '@/util/viewer'
import { ElPopover } from 'element-plus'
import 'element-plus/es/components/popover/style/css'
import '@/assets/css/article.css'
import '@/assets/css/prism-atom-one-light.css'

export default {
	name: "articleArticle",
	components: { CommentList: defineAsyncComponent(() => import('@/components/comment/CommentList')), ElPopover, Tocbot },
	directives: { bodyFont, viewer },
	data() {
		return {
			article: null,
			bigFontSize: false,
			locked: false,
			loadError: '',
			requestId: 0
		}
	},
	computed: {
		articleId() {
			return parseInt(this.$route.params.id)
		},
		hasToc() {
			if (!this.article?.content) return false
			return /<h[1-4](?:\s|>)/i.test(this.article.content)
		},
		...mapState(['siteInfo', 'focusMode', 'articlePasswordDialogVisible'])
	},
	watch: {
		articleId() {
			this.getArticle()
		},
		articlePasswordDialogVisible(visible) {
			if (!visible && this.locked && getArticleToken(`article${this.articleId}`)) {
				this.getArticle()
			}
		}
	},
	beforeUnmount() {
		this.requestId++
		this.$store.commit(SET_FOCUS_MODE, false)
		this.$store.commit(SET_IS_ARTICLE_RENDER_COMPLETE, false)
	},
	created() {
		this.getArticle()
	},
	methods: {
		dateFormat: dateFormat,
		async getArticle() {
			const id = this.articleId
			const requestId = ++this.requestId
			const tokenKey = `article${id}`
			const articleToken = getArticleToken(tokenKey)
			this.article = null
			this.locked = false
			this.loadError = ''
			this.$store.commit(SET_FOCUS_MODE, false)
			this.$store.commit(SET_IS_ARTICLE_RENDER_COMPLETE, false)
			try {
				const { data } = await getArticleById(articleToken || localStorage.getItem('adminToken') || '', id)
				if (requestId !== this.requestId) return
				this.article = data
				document.title = data.title + (this.siteInfo?.webTitleSuffix || '')
				await this.$nextTick()
				if (requestId !== this.requestId) return
				this.$store.commit(SET_IS_ARTICLE_RENDER_COMPLETE, true)
				enhanceArticle(this.$refs.content)
			} catch (error) {
				if (requestId !== this.requestId) return
				if (error.response?.status === 403) {
					removeArticleToken(tokenKey)
					this.locked = true
					this.$store.dispatch('openArticlePassword', id)
				} else {
					this.loadError = error.response?.data?.msg || '文章加载失败'
				}
			}
		},
		changeFocusMode() {
			this.$store.commit(SET_FOCUS_MODE, !this.focusMode)
		},
		goBack() {
			if (window.history.length > 1) {
				this.$router.back()
			} else {
				this.$router.push('/home')
			}
		}
	}
}
</script>

<style scoped>
.article-access {
	padding: 32px 20px;
	text-align: center;
}
</style>
