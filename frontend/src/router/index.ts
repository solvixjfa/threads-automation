import { createRouter, createWebHistory } from 'vue-router'
import { supabase } from '../lib/supabase'

import TutorialView from '../views/TutorialView.vue'
import DashboardView from '../views/DashboardView.vue'
import ProfileLayout from '../views/settings/ProfileLayout.vue'
import AccountView from '../views/settings/AccountView.vue'
import AutoReplyView from '../views/settings/AutoReplyView.vue'
import TemplateView from '../views/settings/TemplateView.vue'
import KnowledgeView from '../views/settings/KnowledgeView.vue'
import AiView from '../views/settings/AiView.vue'
import IntegrationsView from '../views/settings/IntegrationsView.vue'
import AutomationView from '../views/settings/AutomationView.vue'
import ActivityLogsView from '../views/settings/ActivityLogsView.vue'
import LoginView from '../views/LoginView.vue'
import UpdatePasswordView from '../views/UpdatePasswordView.vue'
import ComposerView from '../views/ComposerView.vue'
import VisualStudioView from '../views/content/VisualStudioView.vue'
import RepurposeView from '../views/RepurposeView.vue'
import InboxView from '../views/InboxView.vue'
import PrivacyView from '../views/PrivacyView.vue'
import TermsView from '../views/TermsView.vue'
import DataDeletionView from '../views/DataDeletionView.vue'

import PricingView from '../views/PricingView.vue'
import AdminLayout from '../views/admin/AdminLayout.vue'
import AdminOverview from '../views/admin/AdminOverview.vue'
import AdminUsers from '../views/admin/AdminUsers.vue'
import AdminCrm from '../views/admin/AdminCrm.vue'
import AdminTemplates from '../views/admin/AdminTemplates.vue'
import AdminCrmAnalytics from '../views/admin/AdminCrmAnalytics.vue'
import AdminLiveChat from '../views/admin/AdminLiveChat.vue'
import AdminEmailLeads from '../views/admin/AdminEmailLeads.vue'

import ContentLayout from '../views/content/ContentLayout.vue'
import QueueView from '../views/content/QueueView.vue'
import TrendingView from '../views/content/TrendingView.vue'
import BulkContentView from '../views/content/BulkContentView.vue'

import AnalyticsLayout from '../views/analytics/AnalyticsLayout.vue'
import BestTimeView from '../views/analytics/BestTimeView.vue'
import HookView from '../views/analytics/HookView.vue'
import LengthView from '../views/analytics/LengthView.vue'
import TopicView from '../views/analytics/TopicView.vue'
import SentimentView from '../views/analytics/SentimentView.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', redirect: () => (window.location.hostname === 'admin.ixiera.online' ? '/admin/crm' : '/dashboard') },
    { path: '/login', name: 'login', component: LoginView },
    { path: '/update-password', name: 'update-password', component: UpdatePasswordView },
    { path: '/privacy', name: 'privacy', component: PrivacyView },
    { path: '/terms', name: 'terms', component: TermsView },
    { path: '/data-deletion', name: 'data-deletion', component: DataDeletionView },
    {
      path: '/admin',
      component: AdminLayout,
      meta: { requiresAuth: true, requiresAdmin: true },
      children: [
        { path: '', name: 'admin-overview', component: AdminOverview },
        { path: 'users', name: 'admin-users', component: AdminUsers },
        { path: 'crm', name: 'admin-crm', component: AdminCrm },
        { path: 'live-chat', name: 'admin-live-chat', component: AdminLiveChat },
        { path: 'email-leads', name: 'admin-email-leads', component: AdminEmailLeads },
        { path: 'templates', name: 'admin-templates', component: AdminTemplates },
        { path: 'analytics', name: 'admin-analytics', component: AdminCrmAnalytics },
      ]
    },
    {
      path: '/invoice/:orderId',
      name: 'invoice',
      component: () => import('../views/InvoiceView.vue'),
      meta: { requiresAuth: true },
    },
    { path: '/checkout',
      name: 'checkout',
      component: () => import('../views/CheckoutView.vue'),
      meta: { requiresAuth: true },
    },
    {
      path: '/pricing', name: 'pricing', component: PricingView, meta: { requiresAuth: true } },

    { path: '/tutorial', name: 'tutorial', component: TutorialView, meta: { requiresAuth: true } },
    { path: '/dashboard', name: 'dashboard', component: DashboardView, meta: { requiresAuth: true } },
    {
      path: '/content',
      component: ContentLayout,
      meta: { requiresAuth: true },
      children: [
        { path: 'create', name: 'content-create', component: ComposerView },
        { path: 'studio', name: 'content-studio', component: VisualStudioView },
        { path: 'bulk', name: 'content-bulk', component: BulkContentView },
        { path: 'variant', name: 'content-variant', component: RepurposeView },
        { path: 'queue', name: 'content-queue', component: QueueView },
        { path: 'trending', name: 'content-trending', component: TrendingView },
      ],
    },
    { path: '/comment', name: 'comment', component: InboxView, meta: { requiresAuth: true } },
    {
      path: '/analytics',
      component: AnalyticsLayout,
      meta: { requiresAuth: true },
      children: [
        { path: 'best-time', name: 'analytics-best-time', component: BestTimeView },
        { path: 'hook', name: 'analytics-hook', component: HookView },
        { path: 'length', name: 'analytics-length', component: LengthView },
        { path: 'topic', name: 'analytics-topic', component: TopicView },
        { path: 'sentiment', name: 'analytics-sentiment', component: SentimentView },
      ],
    },
    { path: '/settings', redirect: '/profile' },
    { path: '/settings/:pathMatch(.*)*', redirect: '/profile' },
    {
      path: '/profile',
      component: ProfileLayout,
      meta: { requiresAuth: true },
      children: [
        { path: 'account', name: 'profile-account', component: AccountView },
        { path: 'integrations', name: 'profile-integrations', component: IntegrationsView },
        { path: 'automation', name: 'profile-automation', component: AutomationView },
        { path: 'activity-logs', name: 'profile-activity-logs', component: ActivityLogsView },
        { path: 'auto-reply', name: 'profile-auto-reply', component: AutoReplyView },
        { path: 'templates', name: 'profile-templates', component: TemplateView },
        { path: 'knowledge', name: 'profile-knowledge', component: KnowledgeView },
        { path: 'ai', name: 'profile-ai', component: AiView },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach(async (to, _from, next) => {
  const host = window.location.hostname
  const isAdminHost = host === 'admin.ixiera.online'

  if (host === 'app.ixiera.online' && to.path.startsWith('/admin')) {
    window.location.href = `https://admin.ixiera.online${to.fullPath}`
    return
  }

  const isOAuthCallback = window.location.hash.includes('access_token') || window.location.search.includes('code=')

  if (isOAuthCallback) {
    await new Promise(resolve => setTimeout(resolve, 500))
  }

  const { data: { session } } = await supabase.auth.getSession()

  if (to.meta.requiresAuth && !session) {
    next('/login')
  } else if (isAdminHost && session && !to.path.startsWith('/admin') && !['/privacy', '/terms', '/data-deletion', '/update-password'].includes(to.path)) {
    next('/admin/crm')
  } else if (!isAdminHost && (to.path === '/login' || to.path === '/') && session) {
    next('/dashboard')
  } else {
    next()
  }
})

export default router
