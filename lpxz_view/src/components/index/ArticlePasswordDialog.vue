<template>
	<!--私密文章密码对话框-->
	<el-dialog title="请输入受保护文章密码" width="min(440px, calc(100vw - 32px))"
		:model-value="articlePasswordDialogVisible" :lock-scroll="false"
		:before-close="articlePasswordDialogClosed">
		<!--内容主体-->
		<el-form :model="articlePasswordForm" :rules="formRules" ref="formRef" label-width="80px" @submit.prevent="submitArticlePassword">
			<el-form-item label="密码：" prop="password">
				<el-input v-model="articlePasswordForm.password" type="password" autocomplete="off" />
			</el-form-item>
		</el-form>
		<!--底部-->
		<template v-slot:footer>
			<span>
				<el-button @click="articlePasswordDialogClosed">取 消</el-button>
				<el-button type="primary" :loading="submitting" @click="submitArticlePassword">确 定</el-button>
			</span>
		</template>
	</el-dialog>
</template>

<script>
import { ElButton, ElForm, ElFormItem, ElInput, ElDialog } from 'element-plus'
import 'element-plus/es/components/button/style/css'
import 'element-plus/es/components/form/style/css'
import 'element-plus/es/components/form-item/style/css'
import 'element-plus/es/components/input/style/css'
import 'element-plus/es/components/dialog/style/css'
import { mapState } from "vuex"
import { SET_ARTICLE_PASSWORD_DIALOG_VISIBLE } from "../../store/mutations-types"
import { checkArticlePassword } from "@/api/article"
import { setArticleToken } from '@/util/localStorageToken'

export default {
	components: { ElButton, ElForm, ElFormItem, ElInput, ElDialog },
	name: "ArticlePasswordDialog",
	computed: {
		...mapState(['articlePasswordDialogVisible', 'articlePasswordForm'])
	},
	data() {
		return {
			formRules: {
				password: [{ required: true, message: '请输入密码', trigger: 'change' }]
			},
			submitting: false
		}
	},
	methods: {
		articlePasswordDialogClosed() {
			this.$refs.formRef?.resetFields()
			this.$store.commit(SET_ARTICLE_PASSWORD_DIALOG_VISIBLE, false)
		},
		async submitArticlePassword() {
			if (this.submitting) return
			const valid = await this.$refs.formRef.validate().catch(() => false)
			if (!valid || this.submitting) return
			const form = this.articlePasswordForm
			const { articleId, password } = form
			this.submitting = true
			try {
				const res = await checkArticlePassword({ articleId, password })
				if (!this.articlePasswordDialogVisible || form !== this.articlePasswordForm) return
				setArticleToken(`article${articleId}`, res.data.token, res.data.expiresIn)
				this.articlePasswordDialogClosed()
				await this.$router.push(`/article/${articleId}`)
			} catch (error) {
				if (this.articlePasswordDialogVisible && form === this.articlePasswordForm) {
					this.msgError(error.response?.data?.msg || '请求失败')
				}
			} finally {
				this.submitting = false
			}
		}
	}
}
</script>

<style scoped>
/* .el-dialog__wrapper .el-dialog__body {
	padding: 20px 20px 10px;
}

.el-dialog__wrapper .el-dialog__body .deleteForm .errorTip {
	color: red;
	font-size: 14px;
	line-height: 20px;
	margin: 5px auto;
}

.el-dialog__wrapper .el-dialog__body .deleteForm .el-form-item {
	margin: 0;
}

.el-dialog__wrapper .el-dialog__body .deleteForm .el-form-item .el-form-item__label {
	width: 90px;
}

.el-dialog__wrapper .el-dialog__body .deleteForm .el-form-item .el-select,
.el-dialog__wrapper .el-dialog__body .deleteForm .el-form-item .el-input {
	width: 250px;
}

.el-dialog__wrapper .el-dialog__footer {
	padding-bottom: 15px;
	padding-top: 5px;
} */
</style>
