# -*- coding: utf-8 -*-
"""
用户管理相关页面
包括：注册、个人中心、管理员用户管理
"""

import streamlit as st
import hashlib
from db_utils import (
    create_user, check_username_exists, update_user_password,
    update_user_email, get_all_users, delete_user, get_user_statistics
)


def hash_password(password: str) -> str:
    """密码哈希"""
    return hashlib.sha256(password.encode('utf-8')).hexdigest()


def show_register_page():
    """用户注册页面"""
    st.title("📝 用户注册")
    
    with st.container(border=True):
        st.subheader("创建新账号")
        
        username = st.text_input("用户名", placeholder="请输入用户名（3-20个字符）", key="")
        email = st.text_input("邮箱（可选）", placeholder="example@example.org", key="")
        password = st.text_input("密码", type="password", placeholder="请输入密码（至少6位）", key="")
        confirm_password = st.text_input("确认密码", type="password", placeholder="请再次输入密码", key="")
        
        col1, col2 = st.columns(2)
        
        if col1.button("✅ 注册", type="primary", use_container_width=True):
            # 验证输入
            if not username or not password:
                st.error("❌ 用户名和密码不能为空")
                return
            
            if len(username) < 3 or len(username) > 20:
                st.error("❌ 用户名长度必须在3-20个字符之间")
                return
            
            if len(password) < 6:
                st.error("❌ 密码长度至少6位")
                return
            
            if password != confirm_password:
                st.error("❌ 两次输入的密码不一致")
                return
            
            # 检查用户名是否已存在
            if check_username_exists(username):
                st.error("❌ 该用户名已被使用，请选择其他用户名")
                return
            
            # 创建用户
            pwd_hash = hash_password(password)
            if create_user(username, pwd_hash, 'user', email if email else None):
                st.success("✅ 注册成功！请登录")
                try:
                    from db_utils import log_system_action
                    log_system_action(0, "REGISTER", f"新用户注册: {username}")
                except:
                    pass
                st.balloons()
                # 延迟一下再跳转，让用户看到成功消息
                import time
                time.sleep(1.5)
                st.session_state.current_page = "login"
                st.rerun()
            else:
                st.error("❌ 注册失败，请稍后重试")
        
        if col2.button("⬅️ 返回登录", use_container_width=True):
            st.session_state.current_page = "login"
            st.rerun()


def show_profile_page():
    """个人中心页面"""
    st.title("👤 个人中心")
    
    if not st.session_state.user_info:
        st.warning("请先登录")
        return
    
    user = st.session_state.user_info
    
    # 显示用户基本信息
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown(f"""
        <div style='text-align: center; padding: 20px; background: #f0f2f6; border-radius: 10px;'>
            <h2>👤</h2>
            <h3>{user['username']}</h3>
            <p style='color: #666;'>角色: {user['role']}</p>
            <p style='color: #999; font-size: 12px;'>注册时间: {user['created_at']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        # 获取用户统计
        stats = get_user_statistics(user['user_id'])
        
        st.subheader("📊 我的统计")
        col_stat1, col_stat2, col_stat3 = st.columns(3)
        with col_stat1:
            st.metric("总识别次数", stats['total_recognitions'])
        with col_stat2:
            st.metric("今日识别", stats['today_recognitions'])
        with col_stat3:
            st.metric("常用模型", stats['most_used_model'])
        
        if stats['top_flowers']:
            st.markdown("**最常识别的花卉 Top 5**:")
            for i, flower in enumerate(stats['top_flowers'], 1):
                st.markdown(f"{i}. {flower['zh_name']} ({flower['en_name']}) - {flower['count']}次")
    
    st.divider()
    
    # 修改密码
    st.subheader("🔐 修改密码")
    with st.expander("点击展开修改密码"):
        old_password = st.text_input("当前密码", type="password", key="")
        new_password = st.text_input("新密码", type="password", placeholder="至少6位", key="")
        confirm_new = st.text_input("确认新密码", type="password", key="")
        
        if st.button("更新密码", type="primary"):
            if not old_password or not new_password:
                st.error("请填写所有字段")
                return
            
            if len(new_password) < 6:
                st.error("新密码长度至少6位")
                return
            
            if new_password != confirm_new:
                st.error("两次输入的新密码不一致")
                return
            
            # 验证旧密码
            old_hash = hash_password(old_password)
            if old_hash != user['password_hash']:
                st.error("当前密码错误")
                return
            
            # 更新密码
            new_hash = hash_password(new_password)
            if update_user_password(user['user_id'], new_hash):
                st.success("✅ 密码修改成功！请重新登录")
                st.session_state.logged_in = False
                st.session_state.user_info = None
                st.rerun()
            else:
                st.error("❌ 密码修改失败")
    
    # 修改邮箱
    st.subheader("📧 修改邮箱")
    with st.expander("点击展开修改邮箱"):
        new_email = st.text_input("新邮箱", value=user.get('email', ''), key="")
        
        if st.button("更新邮箱"):
            if update_user_email(user['user_id'], new_email if new_email else None):
                st.success("✅ 邮箱更新成功")
                # 更新session中的用户信息
                st.session_state.user_info = get_user_by_id(user['user_id'])
                st.rerun()
            else:
                st.error("❌ 邮箱更新失败")


def show_user_management_page():
    """管理员用户管理页面"""
    st.title("👥 用户管理")
    
    if not st.session_state.user_info or st.session_state.user_info['role'] != 'admin':
        st.error("❌ 权限不足，仅管理员可访问")
        return
    
    # 获取所有用户
    users = get_all_users()
    
    st.metric("注册用户总数", len(users))
    
    # 显示用户列表
    st.subheader("用户列表")
    
    for user in users:
        with st.container(border=True):
            col_info, col_actions = st.columns([3, 1])
            
            with col_info:
                role_icon = "👑" if user['role'] == 'admin' else "👤"
                st.markdown(f"**{role_icon} {user['username']}**")
                st.caption(f"角色: {user['role']} | 邮箱: {user.get('email', '未设置')} | 注册: {user['created_at']}")
                
                # 显示该用户的统计
                user_stats = get_user_statistics(user['user_id'])
                st.caption(f"识别次数: {user_stats['total_recognitions']} | 今日: {user_stats['today_recognitions']}")
            
            with col_actions:
                if user['username'] != 'admin':  # 不能删除admin
                    if st.button("🗑️ 删除", key=f"del_{user['user_id']}", type="secondary"):
                        if delete_user(user['user_id']):
                            st.success(f"已删除用户 {user['username']}")
                            st.rerun()
                        else:
                            st.error("删除失败")
    
    st.divider()
    
    # 创建新用户（管理员）
    st.subheader("➕ 创建新用户")
    with st.expander("管理员手动创建用户"):
        new_username = st.text_input("用户名", key="")
        new_pwd = st.text_input("密码", type="password", key="")
        new_role = st.selectbox("角色", ["user", "admin"], key="")
        new_email = st.text_input("邮箱", key="")
        
        if st.button("创建用户", type="primary"):
            if new_username and new_pwd:
                if check_username_exists(new_username):
                    st.error("用户名已存在")
                else:
                    pwd_hash = hash_password(new_pwd)
                    if create_user(new_username, pwd_hash, new_role, new_email if new_email else None):
                        st.success(f"✅ 用户 {new_username} 创建成功")
                        st.rerun()
                    else:
                        st.error("创建失败")
            else:
                st.error("请填写用户名和密码")


def log_system_action_from_import(user_id: int, action_type: str, details: str):
    """从本模块记录系统日志"""
    try:
        from db_utils import log_system_action
        log_system_action(user_id, action_type, details)
    except:
        pass
