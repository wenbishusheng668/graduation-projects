package com.service;

import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.service.IService;
import com.utils.PageUtils;
import com.entity.YuyuexiangmuEntity;
import java.util.List;
import java.util.Map;
import com.entity.vo.YuyuexiangmuVO;
import org.apache.ibatis.annotations.Param;
import com.entity.view.YuyuexiangmuView;


/**
 * 预约项目
 *
 * 
 * @email 
 * @date 2025-04-14 15:56:53
 */
public interface YuyuexiangmuService extends IService<YuyuexiangmuEntity> {

    PageUtils queryPage(Map<String, Object> params);
    
   	List<YuyuexiangmuVO> selectListVO(Wrapper<YuyuexiangmuEntity> wrapper);
   	
   	YuyuexiangmuVO selectVO(@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);
   	
   	List<YuyuexiangmuView> selectListView(Wrapper<YuyuexiangmuEntity> wrapper);
   	
   	YuyuexiangmuView selectView(@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);
   	
   	PageUtils queryPage(Map<String, Object> params,Wrapper<YuyuexiangmuEntity> wrapper);

   	

    List<Map<String, Object>> selectValue(Map<String, Object> params,Wrapper<YuyuexiangmuEntity> wrapper);

    List<Map<String, Object>> selectTimeStatValue(Map<String, Object> params,Wrapper<YuyuexiangmuEntity> wrapper);

    List<Map<String, Object>> selectGroup(Map<String, Object> params,Wrapper<YuyuexiangmuEntity> wrapper);



}

