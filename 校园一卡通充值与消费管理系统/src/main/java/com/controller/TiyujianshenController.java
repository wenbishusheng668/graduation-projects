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
import com.utils.UserBasedCollaborativeFiltering;

import com.entity.TiyujianshenEntity;
import com.entity.view.TiyujianshenView;

import com.service.TiyujianshenService;
import com.service.TokenService;
import com.utils.PageUtils;
import com.utils.R;
import com.utils.MPUtil;
import com.utils.MapUtils;
import com.utils.CommonUtil;
import java.io.IOException;
import com.service.StoreupService;
import com.entity.StoreupEntity;

/**
 * 体育健身
 * 后端接口
 * 
 * @email 
 * @date 2025-04-14 15:56:53
 */
@RestController
@RequestMapping("/tiyujianshen")
public class TiyujianshenController {
    @Autowired
    private TiyujianshenService tiyujianshenService;

    @Autowired
    private StoreupService storeupService;





    



    /**
     * 后台列表
     */
    @RequestMapping("/page")
    public R page(@RequestParam Map<String, Object> params,TiyujianshenEntity tiyujianshen,
		HttpServletRequest request){
		String tableName = request.getSession().getAttribute("tableName").toString();
		if(tableName.equals("gongzuorenyuan")) {
			tiyujianshen.setGongzuozhanghao((String)request.getSession().getAttribute("username"));
		}
        //设置查询条件
        EntityWrapper<TiyujianshenEntity> ew = new EntityWrapper<TiyujianshenEntity>();


        //查询结果
		PageUtils page = tiyujianshenService.queryPage(params, MPUtil.sort(MPUtil.between(MPUtil.likeOrEq(ew, tiyujianshen), params), params));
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
    public R list(@RequestParam Map<String, Object> params,TiyujianshenEntity tiyujianshen, 
		HttpServletRequest request){
        //设置查询条件
        EntityWrapper<TiyujianshenEntity> ew = new EntityWrapper<TiyujianshenEntity>();

        //查询结果
		PageUtils page = tiyujianshenService.queryPage(params, MPUtil.sort(MPUtil.between(MPUtil.likeOrEq(ew, tiyujianshen), params), params));
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(page,deSens);
        return R.ok().put("data", page);
    }



	/**
     * 列表
     */
    @RequestMapping("/lists")
    public R list( TiyujianshenEntity tiyujianshen){
       	EntityWrapper<TiyujianshenEntity> ew = new EntityWrapper<TiyujianshenEntity>();
      	ew.allEq(MPUtil.allEQMapPre( tiyujianshen, "tiyujianshen")); 
        return R.ok().put("data", tiyujianshenService.selectListView(ew));
    }

	 /**
     * 查询
     */
    @RequestMapping("/query")
    public R query(TiyujianshenEntity tiyujianshen){
        EntityWrapper< TiyujianshenEntity> ew = new EntityWrapper< TiyujianshenEntity>();
 		ew.allEq(MPUtil.allEQMapPre( tiyujianshen, "tiyujianshen")); 
		TiyujianshenView tiyujianshenView =  tiyujianshenService.selectView(ew);
		return R.ok("查询体育健身成功").put("data", tiyujianshenView);
    }
	
    /**
     * 后台详情
     */
    @RequestMapping("/info/{id}")
    public R info(@PathVariable("id") Long id){
        TiyujianshenEntity tiyujianshen = tiyujianshenService.selectById(id);
        if(null==tiyujianshen.getClicknum()){
            tiyujianshen.setClicknum(0);
        }
		tiyujianshen.setClicknum(tiyujianshen.getClicknum()+1);
		tiyujianshenService.updateById(tiyujianshen);
        tiyujianshen = tiyujianshenService.selectView(new EntityWrapper<TiyujianshenEntity>().eq("id", id));
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(tiyujianshen,deSens);
        return R.ok().put("data", tiyujianshen);
    }

    /**
     * 前台详情
     */
	@IgnoreAuth
    @RequestMapping("/detail/{id}")
    public R detail(@PathVariable("id") Long id){
        TiyujianshenEntity tiyujianshen = tiyujianshenService.selectById(id);
        if(null==tiyujianshen.getClicknum()){
            tiyujianshen.setClicknum(0);
        }
		tiyujianshen.setClicknum(tiyujianshen.getClicknum()+1);
		tiyujianshenService.updateById(tiyujianshen);
        tiyujianshen = tiyujianshenService.selectView(new EntityWrapper<TiyujianshenEntity>().eq("id", id));
        Map<String, String> deSens = new HashMap<>();
        //给需要脱敏的字段脱敏
        DeSensUtil.desensitize(tiyujianshen,deSens);
        return R.ok().put("data", tiyujianshen);
    }
    



    /**
     * 后台保存
     */
    @RequestMapping("/save")
    @SysLog("新增体育健身") 
    public R save(@RequestBody TiyujianshenEntity tiyujianshen, HttpServletRequest request){
        //ValidatorUtils.validateEntity(tiyujianshen);
        tiyujianshenService.insert(tiyujianshen);
        return R.ok().put("data",tiyujianshen.getId());
    }
    
    /**
     * 前台保存
     */
    @SysLog("新增体育健身")
    @RequestMapping("/add")
    public R add(@RequestBody TiyujianshenEntity tiyujianshen, HttpServletRequest request){
        //ValidatorUtils.validateEntity(tiyujianshen);
        tiyujianshenService.insert(tiyujianshen);
        return R.ok().put("data",tiyujianshen.getId());
    }





    /**
     * 修改
     */
    @RequestMapping("/update")
    @Transactional
    @SysLog("修改体育健身")
    public R update(@RequestBody TiyujianshenEntity tiyujianshen, HttpServletRequest request){
        //ValidatorUtils.validateEntity(tiyujianshen);
        //全部更新
        tiyujianshenService.updateById(tiyujianshen);
        return R.ok();
    }



    

    /**
     * 删除
     */
    @RequestMapping("/delete")
    @SysLog("删除体育健身")
    public R delete(@RequestBody Long[] ids){
        tiyujianshenService.deleteBatchIds(Arrays.asList(ids));
        return R.ok();
    }
    
	/**
     * 前台智能排序
     */
	@IgnoreAuth
    @RequestMapping("/autoSort")
    public R autoSort(@RequestParam Map<String, Object> params,TiyujianshenEntity tiyujianshen, HttpServletRequest request,String pre){
        EntityWrapper<TiyujianshenEntity> ew = new EntityWrapper<TiyujianshenEntity>();
        Map<String, Object> newMap = new HashMap<String, Object>();
        Map<String, Object> param = new HashMap<String, Object>();
        // 组装参数
		Iterator<Map.Entry<String, Object>> it = param.entrySet().iterator();
		while (it.hasNext()) {
			Map.Entry<String, Object> entry = it.next();
			String key = entry.getKey();
			String newKey = entry.getKey();
			if (pre.endsWith(".")) {
				newMap.put(pre + newKey, entry.getValue());
			} else if (StringUtils.isEmpty(pre)) {
				newMap.put(newKey, entry.getValue());
			} else {
				newMap.put(pre + "." + newKey, entry.getValue());
			}
		}
		params.put("sort", "clicknum");
        params.put("order", "desc");

		PageUtils page = tiyujianshenService.queryPage(params, MPUtil.sort(MPUtil.between(MPUtil.likeOrEq(ew, tiyujianshen), params), params));
        return R.ok().put("data", page);
    }


    /**
     * 协同算法（基于用户收藏的协同算法）
     */
    @RequestMapping("/autoSort2")
    public R autoSort2(@RequestParam Map<String, Object> params,TiyujianshenEntity tiyujianshen, HttpServletRequest request){
        String userId = request.getSession().getAttribute("userId").toString();
        Integer limit = params.get("limit")==null?10:Integer.parseInt(params.get("limit").toString());
        List<StoreupEntity> storeups = storeupService.selectList(new EntityWrapper<StoreupEntity>().eq("type", 1).eq("tablename", "tiyujianshen"));
        // 创建协同过滤对象
        UserBasedCollaborativeFiltering filter = new UserBasedCollaborativeFiltering();

        // 为指定用户推荐物品
        String targetUser = userId;
        int numRecommendations = limit;
        List<String> recommendations = filter.recommendItems(storeups, "userid", "refid", userId, numRecommendations);

        // 输出推荐结果
        System.out.println("Recommendations for " + targetUser + ":");
        for (String item : recommendations) {
            System.out.println(item);
        }

        EntityWrapper<TiyujianshenEntity> ew = new EntityWrapper<TiyujianshenEntity>();
        ew.in("id", String.join(",", recommendations));
        if(recommendations!=null && recommendations.size()>0 && recommendations.size()>0) {
            ew.last("order by FIELD(id, "+"'"+String.join("','", recommendations)+"'"+")");
        }

        // 根据协同结果查询结果并返回
        PageUtils page = tiyujianshenService.queryPage(params, MPUtil.sort(MPUtil.between(MPUtil.likeOrEq(ew, tiyujianshen), params), params));;
        List<TiyujianshenEntity> pageList = (List<TiyujianshenEntity>)page.getList();
        if(recommendations!=null && recommendations.size()>0 && pageList.size()<limit) {
            int toAddNum = limit-pageList.size();
            ew = new EntityWrapper<TiyujianshenEntity>();
            ew.notIn("id", recommendations);
            ew.orderBy("id", false);
            ew.last("limit "+toAddNum);
            pageList.addAll(tiyujianshenService.selectList(ew));
        } else if(pageList.size()>limit) {
            pageList = pageList.subList(0, limit);
        }
        page.setList(pageList);

        return R.ok().put("data", page);
    }






}
