<template>
  <section class="page">
    <div class="page-title">
      <h1>讲师课程管理</h1>
      <el-button type="primary" @click="dialogVisible = true">创建课程</el-button>
    </div>
    <el-table :data="rows" border>
      <el-table-column prop="title" label="课程" min-width="220" />
      <el-table-column prop="category" label="分类" width="100" />
      <el-table-column label="状态" width="120">
        <template #default="{ row }">
          <el-tag>{{ courseStatusLabel[row.status as CourseStatus] }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="student_count" label="学员" width="90" />
      <el-table-column prop="rating" label="评分" width="90" />
      <el-table-column label="操作" width="220">
        <template #default="{ row }">
          <el-button size="small">编辑</el-button>
          <el-button size="small" @click="archive(row.id)">下架</el-button>
          <el-button size="small" type="primary" @click="openStudentDialog(row)">学生数据</el-button>
        </template>
      </el-table-column>
    </el-table>

    <el-dialog v-model="dialogVisible" title="创建课程" width="520">
      <el-form label-width="88px">
        <el-form-item label="标题"><el-input v-model="form.title" /></el-form-item>
        <el-form-item label="分类"><el-input v-model="form.category" /></el-form-item>
        <el-form-item label="难度">
          <el-select v-model="form.level">
            <el-option label="入门" :value="CourseLevel.BEGINNER" />
            <el-option label="进阶" :value="CourseLevel.INTERMEDIATE" />
            <el-option label="高级" :value="CourseLevel.ADVANCED" />
          </el-select>
        </el-form-item>
        <el-form-item label="价格"><el-input-number v-model="form.price" :min="0" /></el-form-item>
        <el-form-item label="封面"><el-input v-model="form.cover_image" /></el-form-item>
        <el-form-item label="描述"><el-input v-model="form.description" type="textarea" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="create">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="studentDialogVisible" :title="`${currentCourse?.title || ''} - 学生数据`" width="900">
      <el-table :data="students" border v-loading="studentsLoading">
        <el-table-column prop="name" label="学员姓名" min-width="120" />
        <el-table-column prop="email" label="邮箱" min-width="180" />
        <el-table-column label="注册时间" width="180">
          <template #default="{ row }">{{ formatDate(row.enrolled_at) }}</template>
        </el-table-column>
        <el-table-column label="学习进度" min-width="200">
          <template #default="{ row }">
            <div class="progress-cell">
              <el-progress :percentage="Math.round(row.progress)" :stroke-width="10" />
              <span class="progress-text">{{ row.completed_lessons }}/{{ row.total_lessons }} 课时</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="最后学习" width="180">
          <template #default="{ row }">{{ formatDate(row.last_access_at) }}</template>
        </el-table-column>
      </el-table>
      <template #footer>
        <el-button @click="studentDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import request from '@/utils/request'
import { CourseLevel, CourseStatus, courseStatusLabel } from '@/constants/enums'
import { useCourseStore } from '@/stores/courseStore'
import type { Course } from '@/types/course'
import type { StudentProgress } from '@/types/enrollment'

const courseStore = useCourseStore()
const rows = ref<Course[]>([])
const dialogVisible = ref(false)
const form = reactive({
  title: '',
  description: '',
  category: '编程',
  level: CourseLevel.BEGINNER,
  price: 0,
  cover_image: 'https://images.unsplash.com/photo-1516321318423-f06f85e504b3'
})

const studentDialogVisible = ref(false)
const students = ref<StudentProgress[]>([])
const studentsLoading = ref(false)
const currentCourse = ref<Course | null>(null)

async function load() {
  rows.value = await request.get<unknown, Course[]>('/instructor/courses')
}

async function create() {
  await courseStore.createCourse(form)
  dialogVisible.value = false
  await load()
}

async function archive(id: number) {
  await courseStore.updateStatus(id, CourseStatus.ARCHIVED)
  await load()
}

async function openStudentDialog(course: Course) {
  currentCourse.value = course
  studentDialogVisible.value = true
  studentsLoading.value = true
  try {
    students.value = await request.get<unknown, StudentProgress[]>(`/instructor/courses/${course.id}/students`)
  } finally {
    studentsLoading.value = false
  }
}

function formatDate(dateStr: string): string {
  const date = new Date(dateStr)
  return date.toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(load)
</script>

<style scoped>
.progress-cell {
  display: flex;
  align-items: center;
  gap: 12px;
}

.progress-text {
  font-size: 12px;
  color: #6b7280;
  white-space: nowrap;
}
</style>
