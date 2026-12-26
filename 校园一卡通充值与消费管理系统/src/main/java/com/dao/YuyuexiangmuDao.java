package com.dao;

import com.entity.YuyuexiangmuEntity;
import com.baomidou.mybatisplus.mapper.BaseMapper;
import java.util.List;
import java.util.Map;
import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.plugins.pagination.Pagination;

import org.apache.ibatis.annotations.Param;
import com.entity.vo.YuyuexiangmuVO;
import com.entity.view.YuyuexiangmuView;


/**
 * 预约项目
 * 
 * 
 * @email 
 * @date 2025-04-14 15:56:53
 */
public interface YuyuexiangmuDao extends BaseMapper<YuyuexiangmuEntity> {
	
	List<YuyuexiangmuVO> selectListVO(@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);
	
	YuyuexiangmuVO selectVO(@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);
	
	List<YuyuexiangmuView> selectListView(@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);

	List<YuyuexiangmuView> selectListView(Pagination page,@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);

	
	YuyuexiangmuView selectView(@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);
	

    List<Map<String, Object>> selectValue(@Param("params") Map<String, Object> params,@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);

    List<Map<String, Object>> selectTimeStatValue(@Param("params") Map<String, Object> params,@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);

    List<Map<String, Object>> selectGroup(@Param("params") Map<String, Object> params,@Param("ew") Wrapper<YuyuexiangmuEntity> wrapper);



}
