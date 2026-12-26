package com.controller;

import java.math.BigDecimal;
import java.text.SimpleDateFormat;
import java.text.ParseException;
import java.util.*;
import java.lang.*;
import java.math.*;
import java.util.stream.Collectors;
import javax.servlet.http.HttpServletRequest;
import com.entity.TokenEntity;
import com.utils.ValidatorUtils;
import com.utils.DeSensUtil;
import org.apache.commons.lang3.StringUtils;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.format.annotation.DateTimeFormat;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;
import com.baomidou.mybatisplus.mapper.EntityWrapper;
import com.baomidou.mybatisplus.mapper.Wrapper;
import com.annotation.IgnoreAuth;

import com.entity.JiudianguanliyuanEntity;
import com.entity.view.JiudianguanliyuanView;

import com.service.JiudianguanliyuanService;
import com.service.TokenService;
import com.utils.PageUtils;
import com.utils.R;
import com.utils.MPUtil;
import com.utils.MapUtils;
import com.utils.CommonUtil;
import java.io.IOException;

/**
 * 酒店管理员
 * 后端接口
 * 
 * @email 
 * @date 2025-02-25 17:29:10
 */
@RestController
@RequestMapping("/jiudianguanliyuan")
public class JiudianguanliyuanController {
    @Autowired
    private JiudianguanliyuanService jiudianguanliyuanService;






    
	@Autowired
	private TokenService tokenService;
	
	/**
	 * 登录
	 */
	@IgnoreAuth
	@RequestMapping(value = "/login")
	public R login(String username, String password, String captcha, HttpServletRequest request) {
		// 根据登录查询用户信息
        JiudianguanliyuanEntity u = jiudianguanliyuanService.selectOne(new EntityWrapper<JiudianguanliyuanEntity>().eq("gonghao", username));
        // 当用户不存在或验证密码不通过时
		if(u==null || !u.getMima().equals(password)) {
            //账号或密码不正确提示
			return R.error("账号或密码不正确");
		}
		
        // 获取登录token
		String token = tokenService.generateToken(u.getId(), username,"jiudianguanliyuan",  "管理员" );
        //返回token
		return R.ok().put("token", token);
	}


	
	/**
     * 注册
     */
	@IgnoreAuth
    @RequestMapping("/register")
    public R register(@RequestBody JiudianguanliyuanEntity jiudianguanliyuan){
    	//ValidatorUtils.validateEntity(jiudianguanliyuan);
        //根据登录账号获取用户信息判断是否存在该用户，否则返回错误信息
    	JiudianguanliyuanEntity u = jiudianguanliyuanService.selectOne(new EntityWrapper<JiudianguanliyuanEntity>().eq("gonghao", jiudianguanliyuan.getGonghao()));
		if(u!=null) {
			return R.error("注册用户已存在");
		}
        //判断是否存在相同工号，否则返回错误信息
        if(jiudianguanliyuanService.selectCount(new EntityWrapper<JiudianguanliyuanEntity>().eq("gonghao", jiudianguanliyuan.getGonghao()))>0) {
            return R.error("工号已存在");
        }
		Long uId = new Date().getTime();
		jiudianguanliyuan.setId(uId);
        //保存用户
        jiudianguanliyuanService.insert(jiudianguanliyuan);
        return R.ok();
    }

	
	/**
	 * 退出
	 */
	@RequestMapping("/logout")
	public R logout(HttpServletRequest request) {
		request.getSession().invalidate();
		return R.ok("退出成功");
	}
	
	/**
     * 获取用户的session用户信息
     */
    @RequestMapping("/session")
    public R getCurrUser(HttpServletRequest request){
    	Long id = (Long)request.getSession().getAttribute("userId");
        JiudianguanliyuanEntity u = jiudianguanliyuanService.selectById(id);
        return R.ok().put("data", u);
    }
    
    /**
     * 密码重置
     */
    @IgnoreAuth
	@RequestMapping(value = "/resetPass")
    public R resetPass(String username, HttpServletRequest request){
    	//根据登录账号判断是否存在用户信息，否则返回错误信息
        JiudianguanliyuanEntity u = jiudianguanliyuanService.selectOne(new EntityWrapper<JiudianguanliyuanEntity>().eq("gonghao", username));
    	if(u==null) {
    		return R.error("账号不存在");
    	}
        //重置密码为123456
        u.setMima("123456");
        jiudianguanliyuanService.updateById(u);
        return R.ok("密码已重置为：123456");
    }



    /**
     * 后台列表
     */
    @RequestMapping("/page")
    public R page(@RequestParam Map<String, Object> params,JiudianguanliyuanEntity jiudianguanliyuan,
		HttpServletRequest request){
        //设置查询条件
        EntityWrapper<JiudianguanliyuanEntity> ew = new EntityWrapper<JiudianguanliyuanEntity>();


        //查询结果
		PageUtils page = jiudianguanliyuanService.queryPage(params, MPUtil.sort(MPUtil.between(MPUtil.likeOrEq(ew, jiudianguanliyuan), params), params));
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(page,deSens);
        return R.ok().put("data", page);
    }
    
    /**
     * 前台列表
     */
	@IgnoreAuth
    @RequestMapping("/list")
    public R list(@RequestParam Map<String, Object> params,JiudianguanliyuanEntity jiudianguanliyuan, 
		HttpServletRequest request){
        //设置查询条件
        EntityWrapper<JiudianguanliyuanEntity> ew = new EntityWrapper<JiudianguanliyuanEntity>();

        //查询结果
		PageUtils page = jiudianguanliyuanService.queryPage(params, MPUtil.sort(MPUtil.between(MPUtil.likeOrEq(ew, jiudianguanliyuan), params), params));
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(page,deSens);
        return R.ok().put("data", page);
    }



	/**
     * 列表
     */
    @RequestMapping("/lists")
    public R list( JiudianguanliyuanEntity jiudianguanliyuan){
       	EntityWrapper<JiudianguanliyuanEntity> ew = new EntityWrapper<JiudianguanliyuanEntity>();
      	ew.allEq(MPUtil.allEQMapPre( jiudianguanliyuan, "jiudianguanliyuan")); 
        return R.ok().put("data", jiudianguanliyuanService.selectListView(ew));
    }

	 /**
     * 查询
     */
    @RequestMapping("/query")
    public R query(JiudianguanliyuanEntity jiudianguanliyuan){
        EntityWrapper< JiudianguanliyuanEntity> ew = new EntityWrapper< JiudianguanliyuanEntity>();
 		ew.allEq(MPUtil.allEQMapPre( jiudianguanliyuan, "jiudianguanliyuan")); 
		JiudianguanliyuanView jiudianguanliyuanView =  jiudianguanliyuanService.selectView(ew);
		return R.ok("查询酒店管理员成功").put("data", jiudianguanliyuanView);
    }
	
    /**
     * 后台详情
     */
    @RequestMapping("/info/{id}")
    public R info(@PathVariable("id") Long id){
        JiudianguanliyuanEntity jiudianguanliyuan = jiudianguanliyuanService.selectById(id);
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(jiudianguanliyuan,deSens);
        return R.ok().put("data", jiudianguanliyuan);
    }

    /**
     * 前台详情
     */
	@IgnoreAuth
    @RequestMapping("/detail/{id}")
    public R detail(@PathVariable("id") Long id){
        JiudianguanliyuanEntity jiudianguanliyuan = jiudianguanliyuanService.selectById(id);
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(jiudianguanliyuan,deSens);
        return R.ok().put("data", jiudianguanliyuan);
    }
    



    /**
     * 后台保存
     */
    @RequestMapping("/save")
    public R save(@RequestBody JiudianguanliyuanEntity jiudianguanliyuan, HttpServletRequest request){
        //验证字段唯一性，否则返回错误信息
        if(jiudianguanliyuanService.selectCount(new EntityWrapper<JiudianguanliyuanEntity>().eq("gonghao", jiudianguanliyuan.getGonghao()))>0) {
            return R.error("工号已存在");
        }
        //ValidatorUtils.validateEntity(jiudianguanliyuan);
        //验证账号唯一性，否则返回错误信息
        JiudianguanliyuanEntity u = jiudianguanliyuanService.selectOne(new EntityWrapper<JiudianguanliyuanEntity>().eq("gonghao", jiudianguanliyuan.getGonghao()));
        if(u!=null) {
            return R.error("用户已存在");
        }
    	jiudianguanliyuan.setId(new Date().getTime()+new Double(Math.floor(Math.random()*1000)).longValue());
		jiudianguanliyuan.setId(new Date().getTime());
        jiudianguanliyuanService.insert(jiudianguanliyuan);
        return R.ok().put("data",jiudianguanliyuan.getId());
    }
    
    /**
     * 前台保存
     */
    @RequestMapping("/add")
    public R add(@RequestBody JiudianguanliyuanEntity jiudianguanliyuan, HttpServletRequest request){
        //验证字段唯一性，否则返回错误信息
        if(jiudianguanliyuanService.selectCount(new EntityWrapper<JiudianguanliyuanEntity>().eq("gonghao", jiudianguanliyuan.getGonghao()))>0) {
            return R.error("工号已存在");
        }
        //ValidatorUtils.validateEntity(jiudianguanliyuan);
        //验证账号唯一性，否则返回错误信息
        JiudianguanliyuanEntity u = jiudianguanliyuanService.selectOne(new EntityWrapper<JiudianguanliyuanEntity>().eq("gonghao", jiudianguanliyuan.getGonghao()));
        if(u!=null) {
            return R.error("用户已存在");
        }
    	jiudianguanliyuan.setId(new Date().getTime()+new Double(Math.floor(Math.random()*1000)).longValue());
		jiudianguanliyuan.setId(new Date().getTime());
        jiudianguanliyuanService.insert(jiudianguanliyuan);
        return R.ok().put("data",jiudianguanliyuan.getId());
    }





    /**
     * 修改
     */
    @RequestMapping("/update")
    @Transactional
    public R update(@RequestBody JiudianguanliyuanEntity jiudianguanliyuan, HttpServletRequest request){
        //ValidatorUtils.validateEntity(jiudianguanliyuan);
        //验证字段唯一性，否则返回错误信息
        if(jiudianguanliyuanService.selectCount(new EntityWrapper<JiudianguanliyuanEntity>().ne("id", jiudianguanliyuan.getId()).eq("gonghao", jiudianguanliyuan.getGonghao()))>0) {
            return R.error("工号已存在");
        }
        //全部更新
        jiudianguanliyuanService.updateById(jiudianguanliyuan);
        if(null!=jiudianguanliyuan.getGonghao())
        {
            // 修改token
            TokenEntity tokenEntity = new TokenEntity();
            tokenEntity.setUsername(jiudianguanliyuan.getGonghao());
            tokenService.update(tokenEntity, new EntityWrapper<TokenEntity>().eq("userid", jiudianguanliyuan.getId()));
        }
        return R.ok();
    }



    

    /**
     * 删除
     */
    @RequestMapping("/delete")
    public R delete(@RequestBody Long[] ids){
        jiudianguanliyuanService.deleteBatchIds(Arrays.asList(ids));
        return R.ok();
    }
    








}
