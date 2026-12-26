package com.dao;

import com.entity.FuwupingfenEntity;
import com.baomidou.mybatisplus.mapper.BaseMapper;
import java.util.List;
import java.util.Map;
import com.baomidou.mybatisplus.mapper.Wrapper;
import com.baomidou.mybatisplus.plugins.pagination.Pagination;

import org.apache.ibatis.annotations.Param;
import com.entity.vo.FuwupingfenVO;
import com.entity.view.FuwupingfenView;


/**
 * 服务评分
 * 
 * 
 * @email 
 * @date 2025-02-25 17:29:11
 */
public interface FuwupingfenDao extends BaseMapper<FuwupingfenEntity> {
	
	List<FuwupingfenVO> selectListVO(@Param("ew") Wrapper<FuwupingfenEntity> wrapper);
	
	FuwupingfenVO selectVO(@Param("ew") Wrapper<FuwupingfenEntity> wrapper);
	
	List<FuwupingfenView> selectListView(@Param("ew") Wrapper<FuwupingfenEntity> wrapper);

	List<FuwupingfenView> selectListView(Pagination page,@Param("ew") Wrapper<FuwupingfenEntity> wrapper);

	
	FuwupingfenView selectView(@Param("ew") Wrapper<FuwupingfenEntity> wrapper);
	

    List<Map<String, Object>> selectValue(@Param("params") Map<String, Object> params,@Param("ew") Wrapper<FuwupingfenEntity> wrapper);

    List<Map<String, Object>> selectTimeStatValue(@Param("params") Map<String, Object> params,@Param("ew") Wrapper<FuwupingfenEntity> wrapper);

    List<Map<String, Object>> selectGroup(@Param("params") Map<String, Object> params,@Param("ew") Wrapper<FuwupingfenEntity> wrapper);



}
