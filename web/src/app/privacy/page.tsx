import type { Metadata } from "next";
import Link from "next/link";

export const metadata: Metadata = {
    title: "隐私说明 · Privacy",
};

const contact = "https://github.com/kelvinlee97/Perch/issues";

export default function PrivacyPage() {
    return (
        <main className="privacy-page">
            <Link href="/">Perch</Link>

            <section lang="zh-CN">
                <h1 className="font-display">隐私说明</h1>
                <p>更新日期：2026 年 12 月 29 日。本页只说明网页版，它与 Mac app 的数据互不同步。</p>
                <h2>我们保存什么</h2>
                <ul>
                    <li>邮箱和登录凭据，由 Supabase Auth 处理。</li>
                    <li>待办的标题、创建时间、提醒时间和状态。</li>
                    <li>保持登录用的 cookie、记住侧栏开合的 cookie，以及浏览器里保存的语言选择。</li>
                </ul>
                <h2>谁能接触到</h2>
                <p>账号和数据托管在 Supabase，网站托管在 Vercel。两者在技术上可以接触它们处理的数据，包括常规服务器日志。待办没有端到端加密。Perch 没有加入统计或广告。</p>
                <h2>删除</h2>
                <p>待办可以在工作区里删除。目前不能自助注销账号；要删除账号和数据，请开一个 <a href={contact}>GitHub issue</a> 索要私下联系方式，不要在 issue 里写个人信息。</p>
            </section>

            <section lang="en">
                <h1 className="font-display">Privacy</h1>
                <p>Last updated December 29, 2026. This page covers the web workspace only, which does not sync with the Mac app.</p>
                <h2>What we store</h2>
                <ul>
                    <li>Your email address and sign-in credentials, handled by Supabase Auth.</li>
                    <li>Task titles, creation times, reminder times and status.</li>
                    <li>Cookies that keep you signed in and remember whether the sidebar is open, and your language choice in the browser.</li>
                </ul>
                <h2>Who can access it</h2>
                <p>Supabase hosts accounts and data, and Vercel hosts the website. Both can technically access data they process, including ordinary server logs. Tasks are not end-to-end encrypted. Perch adds no analytics or advertising.</p>
                <h2>Deletion</h2>
                <p>You can delete tasks in the workspace. There is no self-service account deletion yet: to delete your account and data, open a <a href={contact}>GitHub issue</a> asking for a private contact. Do not put personal data in the issue.</p>
            </section>
        </main>
    );
}
