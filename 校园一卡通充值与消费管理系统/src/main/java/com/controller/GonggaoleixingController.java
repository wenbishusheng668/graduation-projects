package com.controller;

import java.math.BigDecimal;
import java.text.SimpleDateFormat;
import java.text.ParseException;
import java.util.*;
import java.lang.*;
import java.math.*;
import java.util.stream.Collectors;
import javax.servlet.http.HttpServletRequest;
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
import com.annotation.SysLog;

import com.entity.GonggaoleixingEntity;
import com.entity.view.GonggaoleixingView;

import com.service.GonggaoleixingService;
import com.service.TokenService;
import com.utils.PageUtils;
import com.utils.R;
import com.utils.MPUtil;
import com.utils.MapUtils;
import com.utils.CommonUtil;
import java.io.IOException;

/**
 * 公告类型
 * 后端接口
 * 
 * @email 
 * @date 2025-04-14 15:56:52
 */
@RestController
@RequestMapping("/gonggaoleixing")
public class GonggaoleixingController {
    @Autowired
    private GonggaoleixingService gonggaoleixingService;






    



    /**
     * 后台列表
     */
    @RequestMapping("/page")
    public R page(@RequestParam Map<String, Object> params,GonggaoleixingEntity gonggaoleixing,
		HttpServletRequest request){
        //设置查询条件
        EntityWrapper<GonggaoleixingEntity> ew = new EntityWrapper<GonggaoleixingEntity>();


        //查询结果
		PageUtils page = gonggaoleixingService.queryPage(params, MPUtil.sort(MPUtil.between(MPUtil.likeOrEq(ew, gonggaoleixing), params), params));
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
    public R list(@RequestParam Map<String, Object> params,GonggaoleixingEntity gonggaoleixing, 
		HttpServletRequest request){
        //设置查询条件
        EntityWrapper<GonggaoleixingEntity> ew = new EntityWrapper<GonggaoleixingEntity>();

        //查询结果
		PageUtils page = gonggaoleixingService.queryPage(params, MPUtil.sort(MPUtil.between(MPUtil.likeOrEq(ew, gonggaoleixing), params), params));
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(page,deSens);
        return R.ok().put("data", page);
    }



	/**
     * 列表
     */
    @RequestMapping("/lists")
    public R list( GonggaoleixingEntity gonggaoleixing){
       	EntityWrapper<GonggaoleixingEntity> ew = new EntityWrapper<GonggaoleixingEntity>();
      	ew.allEq(MPUtil.allEQMapPre( gonggaoleixing, "gonggaoleixing")); 
        return R.ok().put("data", gonggaoleixingService.selectListView(ew));
    }

	 /**
     * 查询
     */
    @RequestMapping("/query")
    public R query(GonggaoleixingEntity gonggaoleixing){
        EntityWrapper< GonggaoleixingEntity> ew = new EntityWrapper< GonggaoleixingEntity>();
 		ew.allEq(MPUtil.allEQMapPre( gonggaoleixing, "gonggaoleixing")); 
		GonggaoleixingView gonggaoleixingView =  gonggaoleixingService.selectView(ew);
		return R.ok("查询公告类型成功").put("data", gonggaoleixingView);
    }
	
    /**
     * 后台详情
     */
    @RequestMapping("/info/{id}")
    public R info(@PathVariable("id") Long id){
        GonggaoleixingEntity gonggaoleixing = gonggaoleixingService.selectById(id);
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(gonggaoleixing,deSens);
        return R.ok().put("data", gonggaoleixing);
    }

    /**
     * 前台详情
     */
	@IgnoreAuth
    @RequestMapping("/detail/{id}")
    public R detail(@PathVariable("id") Long id){
        GonggaoleixingEntity gonggaoleixing = gonggaoleixingService.selectById(id);
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(gonggaoleixing,deSens);
        return R.ok().put("data", gonggaoleixing);
    }
    



    /**
     * 后台保存
     */
    @RequestMapping("/save")
    @SysLog("新增公告类型") 
    public R save(@RequestBody GonggaoleixingEntity gonggaoleixing, HttpServletRequest request){
        //验证字段唯一性，否则返回错误信息
        if(gonggaoleixingService.selectCount(new EntityWrapper<GonggaoleixingEntity>().eq("gonggaoleixing", gonggaoleixing.getGonggaoleixing()))>0) {
            return R.error("公告类型已存在");
        }
        //ValidatorUtils.validateEntity(gonggaoleixing);
        gonggaoleixingService.insert(gonggaoleixing);
        return R.ok().put("data",gonggaoleixing.getId());
    }
    
    /**
     * 前台保存
     */
    @SysLog("新增公告类型")
    @RequestMapping("/add")
    public R add(@RequestBody GonggaoleixingEntity gonggaoleixing, HttpServletRequest request){
        //验证字段唯一性，否则返回错误信息
        if(gonggaoleixingService.selectCount(new EntityWrapper<GonggaoleixingEntity>().eq("gonggaoleixing", gonggaoleixing.getGonggaoleixing()))>0) {
            return R.error("公告类型已存在");
        }
        //ValidatorUtils.validateEntity(gonggaoleixing);
        gonggaoleixingService.insert(gonggaoleixing);
        return R.ok().put("data",gonggaoleixing.getId());
    }





    /**
     * 修改
     */
    @RequestMapping("/update")
    @Transactional
    @SysLog("修改公告类型")
    public R update(@RequestBody GonggaoleixingEntity gonggaoleixing, HttpServletRequest request){
        //ValidatorUtils.validateEntity(gonggaoleixing);
        //验证字段唯一性，否则返回错误信息
        if(gonggaoleixingService.selectCount(new EntityWrapper<GonggaoleixingEntity>().ne("id", gonggaoleixing.getId()).eq("gonggaoleixing", gonggaoleixing.getGonggaoleixing()))>0) {
            return R.error("公告类型已存在");
        }
        //全部更新
        gonggaoleixingService.updateById(gonggaoleixing);
        return R.ok();
    }



    

    /**
     * 删除
     */
    @RequestMapping("/delete")
    @SysLog("删除公告类型")
    public R delete(@RequestBody Long[] ids){
        gonggaoleixingService.deleteBatchIds(Arrays.asList(ids));
        return R.ok();
    }
    








}
