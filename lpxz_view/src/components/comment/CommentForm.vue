<template>
	<!-- 评论输入表单 -->
	<div class="form">
		<h3>
			发表评论
			<el-button class="m-small" size="mini" type="primary" @click="$store.commit(SET_PARENT_COMMENT_ID, -1)" v-show="parentCommentId!==-1">取消回复</el-button>
		</h3>
		<el-form :inline="true" :model="commentForm" :rules="formRules" ref="formRef" size="small">
			<el-input ref="commentInput" class="textarea" type="textarea" :rows="5" v-model="commentForm.content" placeholder="评论千万条，友善第一条" maxlength="250" show-word-limit :validate-event="false"></el-input>
			<div class="el-form-item el-form-item--small emoji" @keydown.esc="dismissEmojiWithKeyboard" @focusout="handleEmojiFocusOut">
				<button ref="emojiToggle" type="button" class="emoji-toggle" aria-label="选择表情"
					:aria-expanded="emojiShow" :aria-controls="emojiPanelId" @click="toggleEmojiBox">
					<img :src="emojiGroups[2].items[0].src" alt="">
				</button>
				<div v-if="emojiShow" class="mask" aria-hidden="true" @pointerdown.prevent="closeEmojiBox(true)"></div>
				<div v-show="emojiShow" :id="emojiPanelId" ref="emojiPanel" class="emoji-box" role="group" aria-label="评论表情">
					<div class="emoji-tabs" role="group" aria-label="表情分类">
						<button v-for="(group, index) in emojiGroups" :key="group.label" type="button"
							class="tab-link" :class="{ on: activeEmojiTab === index }"
							:aria-label="group.label" :aria-pressed="activeEmojiTab === index"
							@click="activeEmojiTab = index">
							<img :src="group.items[0].src" alt="">
						</button>
					</div>
					<div v-if="emojiShow" class="emoji-wrap" :key="activeEmojiTab">
						<button v-for="emoji in emojiGroups[activeEmojiTab].items" :key="emoji.name"
							type="button" class="emoji-list" :aria-label="emoji.name.slice(emoji.name.indexOf('_') + 1, -1)" @click="insertEmoji(emoji.name)">
							<img :src="emoji.src" alt="" loading="lazy">
						</button>
					</div>
				</div>
			</div>
			<el-form-item prop="nickname">
				<el-popover placement="bottom" trigger="focus" content="输入QQ号将自动拉取昵称和头像">
					<template #reference>
						<el-input v-model="commentForm.nickname" placeholder="昵称（必填）" :validate-event="false">
							<template v-slot:prefix>
								<i class="el-input__icon el-icon-user"></i>
							</template>
						</el-input>
					</template>
				</el-popover>
			</el-form-item>
			<el-form-item prop="email">
				<el-popover placement="bottom" trigger="focus" content="用于接收回复邮件">
					<template #reference>
						<el-input v-model="commentForm.email" placeholder="邮箱（必填）" :validate-event="false">
							<template v-slot:prefix>
								<i class="el-input__icon el-icon-message"></i>
							</template>
						</el-input>
					</template>
				</el-popover>
			</el-form-item>
			<el-form-item>
				<el-popover placement="bottom" trigger="focus" content="可以让我参观一下吗😊">
					<template #reference>
						<el-input v-model="commentForm.website" placeholder="https://（可选）">
							<template v-slot:prefix>
								<i class="el-input__icon el-icon-map-location"></i>
							</template>
						</el-input>
					</template>
				</el-popover>
			</el-form-item>
			<el-form-item label="订阅回复">
				<el-switch v-model="commentForm.notice"></el-switch>
			</el-form-item>
			<el-form-item>
				<el-button type="primary" size="small" @click="postForm">发表评论</el-button>
			</el-form-item>
		</el-form>
	</div>
</template>

<script>
import { ElButton, ElForm, ElFormItem, ElInput, ElPopover, ElSwitch, ElNotification } from 'element-plus'
import 'element-plus/es/components/button/style/css'
import 'element-plus/es/components/form/style/css'
import 'element-plus/es/components/form-item/style/css'
import 'element-plus/es/components/input/style/css'
import 'element-plus/es/components/popover/style/css'
import 'element-plus/es/components/switch/style/css'
import 'element-plus/es/components/notification/style/css'
	import {mapState} from 'vuex'
	import {checkEmail, checkUrl} from "@/common/reg";
	import {SET_PARENT_COMMENT_ID} from "@/store/mutations-types";
	import tvMapper from '@/plugins/tvMapper.json'
	import aruMapper from '@/plugins/aruMapper.json'
	import paopaoMapper from '@/plugins/paopaoMapper.json'
	import { getArticleToken } from '@/util/localStorageToken'

	const validateWebsite = (rule, value, callback) => {
		if (value) {
			return checkUrl(rule, value, callback)
		}
		callback()
	}
	export default {
		components: { ElButton, ElForm, ElFormItem, ElInput, ElPopover, ElSwitch },
		name: "CommentForm",
		computed: {
			...mapState(['parentCommentId', 'commentForm', 'commentQuery']),
			emojiPanelId() {
				return 'comment-emojis-' + this.parentCommentId
			}
		},
		data() {
			return {
				SET_PARENT_COMMENT_ID,
				formRules: {
					nickname: [
						{required: true, message: '请输入评论昵称'},
						{max: 18, message: '昵称不可多于15个字符'}
					],
					email: [
						{required: true, message: '请输入评论邮箱'},
						{validator: checkEmail}
					],
					website: [
						{required: false},
						{validator: validateWebsite}
					]
				},
				emojiShow: false,
				activeEmojiTab: 0,
				emojiGroups: [
					{ label: '小电视', items: tvMapper },
					{ label: '阿鲁', items: aruMapper },
					{ label: '泡泡', items: paopaoMapper }
				],
				start: 0,
				end: 0,
				lastSubmitAt: 0
			}
		},
		methods: {
			toggleEmojiBox() {
				if (this.emojiShow) {
					this.closeEmojiBox(true)
					return
				}
				const textarea = this.$refs.commentInput.textarea
				this.start = textarea.selectionStart
				this.end = textarea.selectionEnd
				this.emojiShow = true
				this.$nextTick(() => this.$refs.emojiPanel.querySelector('[aria-pressed="true"]').focus())
			},
			insertEmoji(name) {
				const text = this.commentForm.content
				const content = text.slice(0, this.start) + name + text.slice(this.end)
				if (content.length > 250) {
					ElNotification.warning('插入表情后不能超过 250 字')
					return
				}
				this.commentForm.content = content
				this.closeEmojiBox()
				const cursor = this.start + name.length
				this.$nextTick(() => {
					const textarea = this.$refs.commentInput.textarea
					textarea.focus()
					textarea.setSelectionRange(cursor, cursor)
				})
			},
			closeEmojiBox(restoreFocus = false) {
				this.emojiShow = false
				if (restoreFocus) this.$refs.emojiToggle.focus()
			},
			dismissEmojiWithKeyboard(event) {
				if (!this.emojiShow) return
				event.preventDefault()
				event.stopPropagation()
				this.closeEmojiBox(true)
			},
			handleEmojiFocusOut(event) {
				if (this.emojiShow && event.relatedTarget && !event.currentTarget.contains(event.relatedTarget)) {
					this.closeEmojiBox()
				}
			},
			postForm() {
				const now = Date.now()
				if (now - this.lastSubmitAt < 3000) return
				this.lastSubmitAt = now
				const adminToken = window.localStorage.getItem('adminToken')
				if (adminToken) {
					//博主登录后，localStorage中会存储token，在后端设置属性，可以不校验昵称、邮箱
					if (this.commentForm.content === '' || this.commentForm.content.length > 250) {
						return ElNotification({
							title: '评论失败',
							message: '评论内容有误',
							type: 'warning'
						})
					} else {
						return this.$store.dispatch('submitCommentForm', adminToken)
					}
				}
				const articleToken = getArticleToken(`article${this.commentQuery.articleId}`)
				this.$refs.formRef.validate(valid => {
					if (!valid || this.commentForm.content === '' || this.commentForm.content.length > 250) {
						ElNotification({
							title: '评论失败',
							message: '请正确填写评论',
							type: 'warning'
						})
					} else {
						this.$store.dispatch('submitCommentForm', articleToken ? articleToken : '')
					}
				})
			}
		}
	}
</script>

<style>
	.form {
		position: relative;
	}

	.form h3 {
		margin: 5px 0 16px;
		color: #0f172a;
		font-weight: 600;
		font-family: var(--site-body-font);
		font-size: 16px;
	}

	.form .m-small {
		margin-left: 5px;
		padding: 4px 8px;
	}

	.el-form .textarea {
		margin-top: 5px;
		margin-bottom: 15px;
	}

	.el-form textarea {
		padding: 6px 8px;
	}

	.el-form textarea, .el-form input {
		color: black;
	}

	.el-form .el-form-item__label {
		padding-right: 3px;
	}

	.emoji {
		margin-right: 5px;
		position: relative;
		user-select: none;
	}

	.emoji button {
		display: inline-grid;
		place-items: center;
		padding: 0;
		border: 0;
		border-radius: 4px;
		background: transparent;
		cursor: pointer;
	}

	.emoji button:focus-visible {
		outline: 2px solid var(--site-link);
		outline-offset: -2px;
	}

	.emoji-toggle {
		min-width: 44px;
		min-height: 44px;
	}

	.emoji-toggle img,
	.emoji-tabs img {
		width: 22px;
	}

	.emoji-box {
		background: #fff;
		border: 1px solid #e5e9ef;
		box-shadow: 0 11px 12px rgba(106, 115, 133, 0.3);
		border-radius: 8px;
		width: min(340px, calc(100vw - 48px));
		position: absolute;
		top: 100%;
		z-index: 100;
	}

	.emoji-box .emoji-wrap {
		max-height: 185px;
		padding: 4px 8px;
		overflow: auto;
	}

	.emoji-box .emoji-list,
	.emoji-tabs .tab-link {
		width: 40px;
		min-height: 40px;
	}

	.emoji-box .emoji-list img {
		width: 25px;
		height: 25px;
		object-fit: contain;
	}

	.emoji-tabs {
		display: flex;
		gap: 4px;
		padding: 4px 8px;
		background: #f4f4f4;
		border-radius: 8px 8px 0 0;
	}

	.emoji button:hover,
	.emoji-tabs .tab-link.on {
		background: #e7e7e7;
	}

	@media (pointer: coarse) {
		.emoji-box .emoji-list,
		.emoji-tabs .tab-link {
			width: 44px;
			min-height: 44px;
		}
	}

	.mask {
		pointer-events: auto;
		position: fixed;
		z-index: 99;
		top: 0;
		bottom: 0;
		left: 0;
		right: 0;
	}
</style>
