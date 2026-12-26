package com.service;

import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.service.IService;
import com.utils.PageUtils;
import com.entity.FuwupingfenEntity;
import java.util.List;
import java.util.Map;
import com.entity.vo.FuwupingfenVO;
import org.apache.ibatis.annotations.Param;
import com.entity.view.FuwupingfenView;


/**
 * 服务评分
 *
 * 
 * @email 
 * @date 2025-02-25 17:29:11
 */
public interface FuwupingfenService extends IService<FuwupingfenEntity> {

    PageUtils queryPage(Map<String, Object> params);
    
   	List<FuwupingfenVO> selectListVO(Wrapper<FuwupingfenEntity> wrapper);
   	
   	FuwupingfenVO selectVO(@Param("ew") Wrapper<FuwupingfenEntity> wrapper);
   	
   	List<FuwupingfenView> selectListView(Wrapper<FuwupingfenEntity> wrapper);
   	
   	FuwupingfenView selectView(@Param("ew") Wrapper<FuwupingfenEntity> wrapper);
   	
   	PageUtils queryPage(Map<String, Object> params,Wrapper<FuwupingfenEntity> wrapper);

   	

    List<Map<String, Object>> selectValue(Map<String, Object> params,Wrapper<FuwupingfenEntity> wrapper);

    List<Map<String, Object>> selectTimeStatValue(Map<String, Object> params,Wrapper<FuwupingfenEntity> wrapper);

    List<Map<String, Object>> selectGroup(Map<String, Object> params,Wrapper<FuwupingfenEntity> wrapper);



}

